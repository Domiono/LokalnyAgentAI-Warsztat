"""Actual UI acceptance only on disposable owned Android API35/x86_64.
No model/provider injection, no generated app build/install, no external export.
"""
import os,time,re,json,shlex,hashlib,sys,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,dump,capture,OUT,last_turn,wait_for as proven_wait_for
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DATA='/sdcard/Documents/BobQA';MARK=b'untouched-example077'
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.environ.get('ANDROID_SERIAL')=='emulator-5554' and adb('get-serialno').strip()==b'emulator-5554'
assert adb('shell','getprop','ro.build.version.sdk').strip()==b'35' and adb('shell','getprop','ro.product.cpu.abi').strip()==b'x86_64'
ARM=sys.argv[1];assert ARM in ('document','collection','numeric')
sha=lambda b:hashlib.sha256(b).hexdigest()
def root():return ET.fromstring(dump())
def owner():
 hits=set()
 for line in adb('shell','dumpsys','activity','activities').decode('utf-8','replace').splitlines():
  if 'mResumedActivity:' in line or 'topResumedActivity=' in line:
   m=re.search(r'\bu\d+\s+([A-Za-z0-9._]+)/[^\s}]+',line)
   if m:hits.add(m.group(1))
 return next(iter(hits)) if len(hits)==1 else None
def bounds(n):return tuple(map(int,re.findall(r'\d+',n.get('bounds',''))))
def visible(n):
 b=bounds(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def matches(r,label,kind=None,visible_only=True,pkg=PKG):
 return [n for n in r.iter('node') if n.get('package')==pkg and (not kind or n.get('class')==kind) and (not visible_only or visible(n)) and (n.get('content-desc')==label or n.get('text')==label or n.get('class')=='android.widget.Button' and n.get('text','').casefold()==label.casefold())]
def one(xs):return xs[0] if len(xs)==1 else None
def wait(pred,timeout=35):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  r=root();n=pred(r)
  if n is not None and n is not False:return n
  time.sleep(.5)
 (OUT/'last-ui.xml').write_text(dump());raise AssertionError('Expected exact UI unavailable')
def tap(n):
 x,y,X,Y=bounds(n);assert x<X and y<Y
 adb('shell','input','tap',str((x+X)//2),str((y+Y)//2));time.sleep(.35)
def title(r):
 n=one([n for n in r.iter('node') if n.get('package')==PKG and n.get('resource-id')=='android:id/alertTitle'])
 return n.get('text') if n is not None else None
def dialog(t):return wait(lambda r: True if owner()==PKG and title(r)==t else None)
def at(label,kind=None,scroll=False):
 def locate(r):return one(matches(r,label,kind)) if owner()==PKG else None
 r=root();n=locate(r)
 if n is not None:return n
 if scroll:
  expected=title(r);assert expected and owner()==PKG
  for direction in (1,-1):
   for j in range(10):
    r=root();assert title(r)==expected and owner()==PKG
    xs=[n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and visible(n)]
    if not xs:break
    box=one(xs);assert box is not None
    b=bounds(box);fresh=root();assert title(fresh)==expected and owner()==PKG
    nx=one([n for n in fresh.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView' and n.get('scrollable')=='true' and visible(n)])
    assert nx is not None and bounds(nx)==b
    x,y,X,Y=b;assert Y-y>=120
    a=int(y+.30*(Y-y));z=int(y+.70*(Y-y));adb('shell','input','swipe',str((x+X)//2),str(z if direction==1 else a),str((x+X)//2),str(a if direction==1 else z),'300');time.sleep(.35)
    n=locate(root())
    if n is not None:return n
 return wait(locate)
def press(label,kind=None,scroll=False):
 n=at(label,kind,scroll);r=root();m=one(matches(r,label,kind));assert owner()==PKG and m is not None and bounds(m)==bounds(n) and m.get('enabled')=='true';tap(m)
def edit(label,value):
 assert value.isascii() and all(c.isalnum() or c in ' -' for c in value),value
 kind='android.widget.EditText';n=at(label,kind,True);t=title(root());assert t
 def state(r):
  assert title(r)==t and owner()==PKG
  return {x.get('content-desc'):x.get('text','') for x in r.iter('node') if x.get('package')==PKG and x.get('class')==kind and x.get('content-desc')}
 before=state(root());assert label in before
 tap(n);wait(lambda r:one([x for x in matches(r,label,kind) if x.get('focused')=='true']) if owner()==PKG and title(r)==t else None)
 adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 wait(lambda r:one([x for x in matches(r,label,kind) if x.get('focused')=='true' and x.get('text','') in ('',label,'Co program ma robić?')]) if owner()==PKG and title(r)==t else None)
 for i in range(0,len(value),12):
  r=root();assert owner()==PKG and title(r)==t and one([x for x in matches(r,label,kind) if x.get('focused')=='true']) is not None
  adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.15)
 wait(lambda r:one([x for x in matches(r,label,kind) if x.get('focused')=='true' and x.get('text')==value]) if owner()==PKG and title(r)==t else None)
 after=state(root());assert after[label]==value
 for k in (before.keys() & after.keys())-{label}:assert before[k]==after[k],k
 # Back only if keyboard actually served, never blindly dismiss the dialog.
 ime=adb('shell','dumpsys','input_method').decode('utf-8','replace')
 if re.search(r'mInputShown=true|mIsInputViewShown=true|mShowRequested=true',ime):
  adb('shell','input','keyevent','4');time.sleep(.4);assert title(root())==t and owner()==PKG
def choose(label,value):
 k='android.widget.Spinner';n=at(label,k,True)
 def selected(r):
  m=one(matches(r,label,k))
  return m if m is not None and any(x.get('text')==value for x in m.iter('node')) else None
 if selected(root()) is not None:return
 tap(n)
 def opt(r):return one([x for x in matches(r,value) if x.get('class') in ('android.widget.CheckedTextView','android.widget.TextView')]) if owner()==PKG else None
 n=wait(opt);fresh=opt(root());assert fresh is not None and bounds(fresh)==bounds(n);tap(fresh)
 wait(lambda r:selected(r) if owner()==PKG else None)
def prefs():
 for _ in range(10):
  try:return ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'))
  except ET.ParseError:time.sleep(.4)
 raise AssertionError('preferences unavailable')
def history():
 e=prefs().find("string[@name='chat_history']");return json.loads(e.text) if e is not None and e.text else []
def media():
 return adb('shell','run-as',PKG,'sh','-c',shlex.quote('if [ -d files/chat-previews ]; then ls -1 files/chat-previews; fi')).decode().splitlines()
def public_files():
 return sorted(adb('shell','find','/sdcard/Download','/sdcard/Documents','-type','f').decode().splitlines())
def unchanged(base):
 assert history()==base[0] and media()==base[1] and public_files()==base[2] and adb('exec-out','cat',DATA+'/original.txt')==MARK
 assert not any('EXAMPLE077NONCE' in (e.text or '') for e in prefs().iter())
 assert adb('shell','find',DATA,'-maxdepth','1','-type','f').decode().splitlines()==[DATA+'/original.txt']
def menu():
 press('Narzędzia i ustawienia');press('Tworzenie programu (test lokalny)')
def start():
 adb('shell','am','start','-W','-n',ACT);proven_wait_for(lambda r:True if owner()==PKG and any(n.get('package')==PKG for n in r.iter('node')) else None,timeout=60)
def setup():
 adb('shell','mkdir','-p',DATA);f=OUT/'original.txt';f.write_bytes(MARK);adb('push',str(f),DATA+'/original.txt');start()
 # Exact initial URI QA hook only. Actual provider grant and selected project.
 press('Projekt: wybierz folder')
 picker=('com.google.android.documentsui','com.android.documentsui')
 n=wait(lambda r:one([n for n in r.iter('node') if n.get('package') in picker and n.get('text','').upper()=='USE THIS FOLDER' and n.get('enabled')=='true' and visible(n)]))
 r=root();assert any(n.get('package') in picker and n.get('text')=='BobQA' for n in r.iter('node'));tap(n)
 n=wait(lambda r:one([n for n in r.iter('node') if n.get('package') in picker and n.get('text','').upper()=='ALLOW' and visible(n)]));tap(n)
 at('Projekt: BobQA · Zmień');menu();dialog('Włączyć tworzenie programu (test lokalny)?');press('Włącz','android.widget.Button');dialog('Tworzenie programu')
GOALS={'document':'Czytaj dokument w lokalnym podgladzie','collection':'Sumuj zmierzone czasy','numeric':'Policz dwie wartosci'}
def draft():
 if title(root())!='Tworzenie programu':menu()
 dialog('Tworzenie programu')
 if ARM=='document':
  press('Nowy program dokumentów');dialog('Cel programu dokumentów offline');edit('Cel programu dokumentów',GOALS[ARM]);press('Ustaw pola i kroki','android.widget.Button')
  dialog('Pola i kroki dokumentów (bez kodu)');edit('Nazwa programu dokumentów','Podglad protokolu');edit('Nazwa dokumentu 1','Protokol');choose('Format dokumentu 1','DOCX')
  press('Dodaj wynik',scroll=True);edit('Nazwa wyniku 1','Tresc');choose('Źródło wyniku 1','f1 · dokument 1');choose('Eksport wyniku 1','TXT')
 elif ARM=='collection':
  press('Nowy program rejestru');dialog('Cel programu rejestru offline');edit('Cel programu rejestru',GOALS[ARM]);press('Ustaw pola i kroki','android.widget.Button')
  dialog('Pola i kroki rejestru (bez kodu)');edit('Nazwa programu rejestru','Czas obslugi');edit('Nazwa pola wpisu 1','Minuty');choose('Typ pola wpisu 1','Liczba')
  press('Dodaj krok rejestru',scroll=True);choose('Działanie rejestru 1','Suma');choose('Źródło kroku rejestru 1','records · Zapisane wpisy');choose('Pole działania rejestru 1','f1 · Minuty')
  press('Dodaj wynik rejestru',scroll=True);edit('Nazwa wyniku rejestru 1','Razem');choose('Źródło wyniku rejestru 1','r1 · Krok 1');choose('Zapis wyniku rejestru 1','TXT')
 else:
  press('Nowy program');dialog('Cel programu offline');edit('Cel programu',GOALS[ARM]);press('Zaproponuj plan','android.widget.Button')
  dialog('Pola i działania programu (bez kodu)');edit('Nazwa programu','Dwie wartosci');edit('Nazwa pola 1','Piersza');edit('Nazwa pola 2','Druga')
  press('Dodaj działanie',scroll=True);edit('Nazwa działania 1','Suma');choose('Pierwsze pole działania 1','p1 · Piersza');choose('Operator działania 1','+');choose('Drugie pole działania 1','p2 · Druga')
 press('Pokaż plan','android.widget.Button');dialog('Sprawdź plan programu')
def sample_begin():
 press('Próba na przykładzie','android.widget.Button')
 if ARM=='document':dialog('Wymyślone dane dokumentów')
 else:dialog('Ile wymyślonych wpisów sprawdzić?');press('2 wpisy');dialog('Wymyślony wpis 1 z 2')
def sample_run(expected):
 sample_begin()
 if ARM=='document':
  edit('Protokol — przykładowy już odczytany tekst DOCX','EXAMPLE077NONCE')
  press('Dalej','android.widget.Button');actual='EXAMPLE077NONCE';label='Tresc'
 else:
  edit('Minuty (liczba)','19');press('Dalej','android.widget.Button');dialog('Wymyślony wpis 2 z 2');edit('Minuty (liczba)','23');press('Dalej','android.widget.Button');actual='42';label='Razem'
 dialog('Sprawdzić oczekiwany wynik?');press('Wpisz oczekiwane','android.widget.Button');dialog('Oczekiwane wyniki');edit(label+' — dokładny oczekiwany podgląd',expected);press('Dalej','android.widget.Button')
 dialog('Wyniki próby programu')
 prefix='Wyniki zgodne z wpisanym oczekiwaniem.' if expected==actual else 'Wyniki różnią się od wpisanego oczekiwania.'
 limitation='Próba logiki na wpisanych przykładowych danych, nie kompilacja ani test APK.'
 r=root();assert any(n.get('package')==PKG and n.get('text','').startswith(prefix+'\n\n'+label+':\n'+actual+'\n\n'+limitation) for n in r.iter('node'))
 print('PASS actual example '+('exact' if expected==actual else 'mismatch')+' output '+actual,flush=True)
 (OUT/('matched.xml' if expected==actual else 'mismatch.xml')).write_text(dump());press('Wróć do planu','android.widget.Button');dialog('Sprawdź plan programu')
def keep(base):
 press('Przygotuj źródła','android.widget.Button');dialog('Zachować źródła ZIP?');unchanged(base)
 press('Zachowaj źródła','android.widget.Button')
 last_turn('Zachowałem zweryfikowane źródła programu Android (ZIP).',submitted=GOALS[ARM]);h=history();assert len(h)==len(base[0])+2
 row=h[-1];a=row['anchor'];name=row['archive'];assert name==a['source_sha']+'.zip' and a['archive_sha']==a['source_sha'] and a['build_state']=='source_ready' and 'program_receipt070' in row
 assert set(media())-set(base[1])=={name}
 raw=adb('exec-out','run-as',PKG,'cat','files/chat-previews/'+name);assert sha(raw)==a['source_sha']
 import program_backend071 as backend
 import zipfile,io
 with zipfile.ZipFile(io.BytesIO(raw)) as z:assert all(b'EXAMPLE077NONCE' not in z.read(n) for n in z.namelist())
 assert backend.valid_archive(raw,a)
 g=backend.source_goal(raw);assert g and g['platform']==('android' if ARM=='document' else 'android_records')
 if ARM=='document':assert g['nodes']==[{'id':'f1','op':'file','format':'docx','label':'Protokol'}] and g['outputs']==[{'ref':'f1','label':'Tresc','export':'txt'}]
 else:assert g['nodes']==[{'id':'r1','op':'sum','input':'records','field':'f1'}] and g['fields']==[{'id':'f1','label':'Minuty','type':'liczba'}] and g['outputs']==[{'ref':'r1','label':'Razem','export':'txt'}]
 assert b'EXAMPLE077NONCE' not in raw and 'EXAMPLE077NONCE' not in json.dumps(h) and adb('exec-out','cat',DATA+'/original.txt')==MARK and public_files()==base[2]
 (OUT/'source-receipt.json').write_text(json.dumps({'sha256':sha(raw),'bytes':len(raw),'goal':g,'history_rows':len(h),'source_only':True},ensure_ascii=False))
 adb('shell','am','force-stop',PKG);start();assert history()==h and adb('exec-out','run-as',PKG,'cat','files/chat-previews/'+name)==raw
 print('PASS separate explicit prepare/keep exact independently verified source ZIP and restart',flush=True)
def main():
 setup();base=(history(),media(),public_files());assert base[:2]==([],[]) and DATA+'/original.txt' in base[2]
 draft()
 if ARM=='numeric':
  assert not matches(root(),'Próba na przykładzie','android.widget.Button',False)
  press('Anuluj','android.widget.Button');unchanged(base);print('PASS unsupported numeric review unchanged; no sample or output',flush=True);return
 sample_begin();press('Wróć do planu','android.widget.Button');dialog('Sprawdź plan programu');unchanged(base)
 # Home/onStop increments actual programEpoch; leave old modal, resume actual app.
 sample_begin();adb('shell','input','keyevent','3');wait(lambda r:True if owner()!=PKG else None);start()
 # If old modal is retained by Activity, its explicit callback must be stale.
 r=root()
 if title(r) in ('Wymyślone dane dokumentów','Wymyślony wpis 1 z 2'):
  press('Dalej','android.widget.Button');wait(lambda r:True if title(r) is None else None)
 assert title(root()) not in ('Wyniki próby programu','Sprawdź plan programu','Sprawdzić oczekiwany wynik?','Oczekiwane wyniki');unchanged(base)
 # Restart proves no sample or callback replay; no hidden state injection.
 adb('shell','am','force-stop',PKG);start();unchanged(base)
 print('PASS cancel, old foreground owner invalidation, restart without replay/save',flush=True)
 draft();sample_run('EXAMPLE077NONCE' if ARM=='document' else '42');unchanged(base)
 sample_run('WRONG' if ARM=='document' else '43');unchanged(base)
 print('PASS no history/media/project export before separately approved source',flush=True)
 keep(base);print('PASS native sample review '+ARM,flush=True)
if __name__=='__main__':main()
