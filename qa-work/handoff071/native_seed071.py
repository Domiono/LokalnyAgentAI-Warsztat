"""Inherited exact visual seed controls; synthetic disposable Android only.
Source: stage06-startup android_document_host071, android_collection_host071,
android_program_pilot070. No import executes a UI action.
"""
import os,time,re,json,shlex,hashlib,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob'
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
 # Changing an operation may relayout and move the same spinner off-screen.
 # Re-find it by its exact accessible label; do not tap or choose again.
 exact(label,'android.widget.Spinner',True)
 wait_for(lambda r:spinner_node(r,label,value));capture('program-operator-selected')

def menu():
 tap(node('Narzędzia i ustawienia'));tap(node('Tworzenie programu (test lokalny)'))

DOCUMENT_GOAL='Wypisz braki w notatkach i pokaz niskie zapasy.'

def draft_document():
 tap(exact('Nowy program dokumentów'));enter('Cel programu dokumentów',DOCUMENT_GOAL);tap(exact('Ustaw pola i kroki'))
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

COLLECTION_GOAL='Zapisuj rowery, wyszukuj po nazwie i sumuj oplaty.'

def draft_collection():
 tap(exact('Nowy program rejestru'));enter('Cel programu rejestru',COLLECTION_GOAL);tap(exact('Ustaw pola i kroki'))
 enter('Nazwa programu rejestru','Rejestr rowerow');enter('Nazwa pola wpisu 1','Rower')
 tap(exact('Dodaj pole wpisu',scroll=True));enter('Nazwa pola wpisu 2','Oplata');spinner_choice('Typ pola wpisu 2','Liczba')
 tap(exact('Dodaj parametr filtra',scroll=True));enter('Nazwa parametru filtra 1','Szukana nazwa')
 tap(exact('Dodaj krok rejestru',scroll=True));spinner_choice('Działanie rejestru 1','Filtruj');spinner_choice('Źródło kroku rejestru 1','records · Zapisane wpisy');spinner_choice('Pole działania rejestru 1','f1 · Rower');spinner_choice('Parametr działania rejestru 1','p1 · Szukana nazwa');spinner_choice('Porównanie rejestru 1','Zawiera')
 tap(exact('Dodaj krok rejestru',scroll=True));spinner_choice('Działanie rejestru 2','Suma');spinner_choice('Źródło kroku rejestru 2','r1 · Krok 1');spinner_choice('Pole działania rejestru 2','f2 · Oplata')
 tap(exact('Dodaj wynik rejestru',scroll=True));spinner_choice('Źródło wyniku rejestru 1','r2 · Krok 2');enter('Nazwa wyniku rejestru 1','Lacznie');spinner_choice('Zapis wyniku rejestru 1','TXT')
 tap(exact('Pokaż plan'));node('Sprawdź plan programu');node('Zsumuj Oplata');capture('collection-preview')

NUMERIC_GOAL='Policz przejechane kilometry w miesiacu.'

def draft_numeric():
 tap(exact('Nowy program'));enter('Cel programu',NUMERIC_GOAL);tap(exact('Zaproponuj plan'))
 enter('Nazwa programu','Dystans miesieczny')
 for label,value in [('Nazwa pola 1','Liczba dni'),('Minimum pola 1','1'),('Maksimum pola 1','30'),('Nazwa pola 2','Kilometry dziennie')]:enter(label,value)
 tap(exact('Całkowite pole 1',scroll=True));tap(exact('Dodaj działanie',scroll=True))
 enter('Nazwa działania 1','Kilometry razem');spinner_choice('Operator działania 1','*')
 tap(exact('Pokaż plan'));node('Kilometry razem: Liczba dni*Kilometry dziennie');capture('program-preview')
