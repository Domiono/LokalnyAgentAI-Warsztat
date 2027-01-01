"""Disposable emulator actual text browser and signed typed review; loopback via adb reverse."""
import os,time,shlex,re,json,sys,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,wait_for,node,tap,dump
import ui_fixture071 as F
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
TRACE=Path(sys.argv[1]);assert TRACE.is_file()
SEARCH=[F.DOMAIN,'/html/?q='+F.QUERY.replace(' ','+')];A=['norvel-1.example.org','/docs'];B=['norvel-2.example.org','/docs']
def trace():return [json.loads(s) for s in TRACE.read_text().splitlines() if s]
def button(text):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.Button' and n.get('enabled')=='true' and n.get('text','').casefold()==text.casefold()),None),timeout=30)
def exact(text):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==text),None),timeout=30)
def edit(label=None):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and (label is None or n.get('content-desc')==label)),None),timeout=15)
def enter(value,label=None):
 for attempt in range(3):
  f=edit(label);tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
  for i in range(0,len(value),10):adb('shell','input','text',shlex.quote(value[i:i+10].replace(' ','%s')));time.sleep(.15)
  try:
   wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==value and (label is None or n.get('content-desc')==label)),None),timeout=8);adb('shell','input','keyevent','4');return
  except RuntimeError:pass
 raise AssertionError('could not enter exact fixture value '+value)
def reveal_button(text):
 for i in range(16):
  root=ET.fromstring(dump());found=next((x for x in root.iter('node') if x.get('class')=='android.widget.Button' and x.get('text')==text),None)
  if found is not None:return found
  sv=next(n for n in root.iter('node') if n.get('class')=='android.widget.ScrollView');a,b,c,d=map(int,re.findall(r'\d+',sv.get('bounds','')));x=(a+c)//2;y1,y2=(d-40,b+40) if i<8 else (b+40,d-40);adb('shell','input','swipe',str(x),str(y1),str(x),str(y2),'450');time.sleep(.6)
 capture('discovery071-unrevealed');raise AssertionError(text)
def check_search_body(name):
 t=node(F.S1).get('text','');assert F.S2 in t and F.A in t and F.B in t and not any(x in t for x in ('FAKE','DECOY','norvel-decoy'));capture(name)
def current(address):wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==address),None),timeout=30)
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(5);assert trace()==[]
tap(button('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie');tap(node('Przeglądarka Boba'));enter(F.QUERY);tap(button('Sieć'));node('Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.');assert trace()==[];capture('discovery071-local-held')
tap(button('Czat'));tap(button('Ta wiadomość: lokalnie (bez publicznych i zdalnych odczytów)'));node('Ta wiadomość: standardowo');tap(node('Przeglądarka Boba'));enter(F.QUERY);tap(button('Sieć'));node('Odczyt gotowy.');check_search_body('discovery071-visible-search');assert trace()==[SEARCH];tap(reveal_button('Norvel Alpha\n'+F.A));current(F.A);node('Odczyt gotowy.');node('Pierwszy dokument techniczny zawiera jawne dane testowe o buforze.');assert trace()==[SEARCH,A];capture('discovery071-selected-source');tap(button('Wstecz'));current(F.QUERY);node('Poprzedni odczyt, bez ponownego połączenia.');check_search_body('discovery071-cached-search');assert trace()==[SEARCH,A]
tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów');tap(button('Zatwierdź dokładnie'));node('Przegląd gotowy');tap(button('Przegląd cytatów (test)'));tap(exact('Sprawdź konkretne pola w publicznych źródłach'))
for label,v in [('Pytanie publiczne',F.QUESTION),('Pole 1',F.LABEL),('Jednostka 1','MiB')]:enter(v,label)
tap(button('Przejrzyj zakres'));node('Zatwierdzić dokładny publiczny zakres?');node(F.QUERY);assert trace()==[SEARCH,A];capture('discovery071-typed-preview');tap(button('Zatwierdź dokładnie'));node('Wynik przeglądu cytatów');t=node('sprzeczne deklaracje').get('text','');assert F.ROW_A in t and F.ROW_B in t and F.A in t and F.B in t and 'Prawdziwość twierdzeń niepotwierdzona.' in t and not any(x in t for x in ('FAKE','DECOY'));assert trace()==[SEARCH,A,SEARCH,A,B];capture('discovery071-typed-result');tap(button('Zamknij'));tap(button('Przegląd cytatów (test)'));tap(exact('Pokaż ostatni wynik pól'));node('Zachowany wynik, bez ponownego połączenia.');node(F.ROW_A);node(F.ROW_B);assert trace()==[SEARCH,A,SEARCH,A,B];capture('discovery071-typed-repeat');tap(button('Zamknij'))
print('PASS actual Android UI discovery exact visible results/snippets, selected source and cached history, approved typed conflict, no hidden/ad/duplicate requests, local-only zero.',flush=True)
