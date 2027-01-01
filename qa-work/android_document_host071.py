"""Actual disposable UI + native Keystore + SAF. No QA model/key substitution."""
import os,time,re,json,shlex,hashlib,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';DATA='/sdcard/Documents/BobQA';ACT=PKG+'/pl.localagent.ai.MainActivity'
GOAL='Wypisz braki w notatkach i pokaz niskie zapasy.'
def history():
 for _ in range(10):
  try:
   e=ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml')).find("string[@name='chat_history']")
   return json.loads(e.text) if e is not None else []
  except (ET.ParseError,ValueError):time.sleep(.4)
 raise AssertionError('history unavailable')
def bounds(n):
 return list(map(int,re.findall(r'\d+',n.get('bounds',''))))
def visible(n):
 b=bounds(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def exact(text,kind=None,scroll=False):
 def locate():
  r=ET.fromstring(dump())
  return next((n for n in r.iter('node') if visible(n) and (kind is None or n.get('class')==kind) and (n.get('text')==text or n.get('content-desc')==text or (n.get('class')=='android.widget.Button' and n.get('text','').casefold()==text.casefold()))),None)
 n=locate()
 if n is not None:return n
 if scroll:
  for direction in (1,-1):
   for j in range(25):
    r=ET.fromstring(dump());box=next((x for x in r.iter('node') if x.get('class')=='android.widget.ScrollView' and visible(x)),None)
    if box is None:break
    x,y,x2,y2=bounds(box);a=int(y+(y2-y)*.25);b=int(y+(y2-y)*.75)
    adb('shell','input','swipe',str((x+x2)//2),str(b if direction==1 else a),str((x+x2)//2),str(a if direction==1 else b),'300');time.sleep(.5)
    n=locate()
    if n is not None:return n
 return wait_for(lambda r:next((n for n in r.iter('node') if visible(n) and (kind is None or n.get('class')==kind) and (n.get('text')==text or n.get('content-desc')==text or (n.get('class')=='android.widget.Button' and n.get('text','').casefold()==text.casefold()))),None))
def enter(label,value):
 tap(exact(label,'android.widget.EditText',True));adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 for i in range(0,len(value),12):
  adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.15)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('content-desc')==label and n.get('text')==value),None),timeout=15)
 adb('shell','input','keyevent','4');time.sleep(.3)
def spinner_node(root,label,selected=None):
 matches=[n for n in root.iter('node') if n.get('class')=='android.widget.Spinner' and n.get('content-desc')==label and n.get('clickable')=='true' and visible(n)]
 if len(matches)!=1:return None
 n=matches[0]
 if selected is not None and not any(x.get('text')==selected and visible(x) for x in n.iter('node')):return None
 return n
def spinner_choice(label,value):
 # The preceding TextView has the same visible label but is not clickable.
 # Select only the actual accessible Spinner, then verify its selected child.
 exact(label,'android.widget.Spinner',True)
 tap(wait_for(lambda r:spinner_node(r,label)))
 def option(root):
  matches=[n for n in root.iter('node') if n.get('class') in ('android.widget.CheckedTextView','android.widget.TextView') and n.get('text')==value and visible(n)]
  return matches[0] if len(matches)==1 else None
 selected=wait_for(option);capture('program-operator-popup')
 tap(selected)
 wait_for(lambda r:spinner_node(r,label,value));capture('program-operator-selected')
def menu():
 tap(node('Narzędzia i ustawienia'));tap(node('Tworzenie programu (test lokalny)'))
def draft():
 tap(exact('Nowy program dokumentów'));enter('Cel programu dokumentów',GOAL);tap(exact('Ustaw pola i kroki'))
 enter('Nazwa programu dokumentów','Przeglad magazynu');enter('Nazwa dokumentu 1','Notatki')
 tap(exact('Dodaj dokument',scroll=True));enter('Nazwa dokumentu 2','Zapasy');spinner_choice('Format dokumentu 2','CSV');spinner_choice('Separator CSV 2','Średnik')
 def op(i,action,source):
  tap(exact('Dodaj krok',scroll=True));spinner_choice('Działanie kroku '+str(i),action);spinner_choice('Źródło kroku '+str(i),source)
 op(1,'Podziel na wiersze','f1 · dokument 1')
 op(2,'Filtruj wiersze','r1 · krok 1');enter('Szukany tekst 2','brak')
 op(3,'Policz pozycje','r2 · krok 2')
 op(4,'Filtruj tabelę','f2 · dokument 2');enter('Kolumna filtra 4','Status');enter('Szukany tekst 4','Niski');spinner_choice('Porównanie 4','Równa się');tap(exact('Rozróżniaj wielkość liter 4',scroll=True))
 op(5,'Wybierz kolumny','r4 · krok 4');enter('Kolumny rozdzielone znakiem | 5','Towar|Ilosc')
 def out(i,ref,name,export):
  tap(exact('Dodaj wynik',scroll=True));spinner_choice('Źródło wyniku '+str(i),ref);enter('Nazwa wyniku '+str(i),name);spinner_choice('Eksport wyniku '+str(i),export)
 out(1,'r2 · krok 2','Braki','TXT');out(2,'r3 · krok 3','Liczba brakow','Tylko podgląd');out(3,'r5 · krok 5','Niskie zapasy','CSV')
 tap(exact('Pokaż plan'));node('Sprawdź plan programu');node('Kolumny Towar, Ilosc');capture('document-preview')
def export(name):
 tap(node('Zapisz źródła programu offline (ZIP)'))
 # Android DocumentsUI provider shows actual file name field and explicit save.
 f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and visible(n)),None));tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',name)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==name),None))
 tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper() in ('SAVE','ZAPISZ')),None)))
 node('Źródła ZIP zapisane i potwierdzone.');capture('source-saved')
 # Locate exact named local output; no guess about picker default directory.
 paths=adb('shell','find','/sdcard/Download','/sdcard/Documents','-name',name).decode().splitlines();assert len(paths)==1,paths
 return adb('exec-out','cat',paths[0])
adb('shell','mkdir','-p',DATA)
f=OUT/'original.txt';f.write_bytes(b'untouched');adb('push',str(f),DATA+'/original.txt')
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)));tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
menu();node('Włączyć tworzenie programu (test lokalny)?');tap(exact('Włącz'));draft();before=history();tap(exact('Anuluj'));assert history()==before
menu();draft();tap(exact('Przygotuj źródła'));node('Zachować źródła ZIP?');assert history()==before;tap(exact('Zachowaj źródła'));last_turn('Zachowałem zweryfikowane źródła programu Android (ZIP).',submitted=GOAL)
h=history();row=h[-1];assert row['anchor']['kind']=='document_flow070' and 'program_receipt070' in row
raw=export('Bob-document-source-qa1.zip');assert hashlib.sha256(raw).hexdigest()==row['anchor']['source_sha']
import io,zipfile,document_graph070
g=document_graph070.source_goal(raw);assert g and g['title']=='Przeglad magazynu'
assert [x['op'] for x in g['nodes']]==['file','file','lines','filter_lines','count','where','columns'];assert g['nodes'][-1]['columns']==['Towar','Ilosc']
assert [x['export'] for x in g['outputs']]==['txt','none','csv']
assert g['nodes'][3]['literal']=='brak' and g['nodes'][5]['column']=='Status' and g['nodes'][5]['literal']=='Niski'
(OUT/'document-source-proof.json').write_text(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'goal':g,'members':{n:hashlib.sha256(zipfile.ZipFile(io.BytesIO(raw)).read(n)).hexdigest() for n in zipfile.ZipFile(io.BytesIO(raw)).namelist()}},ensure_ascii=False),encoding='utf-8')
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5);assert history()==h
assert export('Bob-document-source-qa2.zip')==raw
menu();tap(exact('Wyłącz test'));assert history()==h
assert not any('Zapisz źródła programu offline (ZIP)' in n.get('text','') for n in ET.fromstring(dump()).iter('node'))
assert adb('exec-out','cat',DATA+'/original.txt')==b'untouched'
print('PASS native document visual DAG review/cancel/keep, exact source and receipt, SAF export after restart, disable hides export and original unchanged',flush=True)
