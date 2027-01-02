"""Actual API35 signed capture expiry/removal UI; deterministic QA clock, exact four loopback GET."""
import os,time,shlex,json,sys,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,wait_for,node,tap,dump
import pin_fixture072 as F
import memory_browser_bridge072 as M
from android_input065 import send_exact
from android_controls import last_turn
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-');TRACE=Path(sys.argv[1]);assert TRACE.is_file()
def trace():return [json.loads(s) for s in TRACE.read_text().splitlines() if s]
def button(text):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.Button' and n.get('enabled')=='true' and n.get('text','').casefold()==text.casefold()),None),timeout=30)
def exact(text):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==text),None),timeout=30)
def edit(label=None):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and (label is None or n.get('content-desc')==label)),None),timeout=15)
def enter(value,label=None):
 for attempt in range(3):
  f=edit(label);tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
  for i in range(0,len(value),10):adb('shell','input','text',shlex.quote(value[i:i+10].replace(' ','%s')));time.sleep(.15)
  try:wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==value and (label is None or n.get('content-desc')==label)),None),timeout=8);adb('shell','input','keyevent','4');return
  except RuntimeError:pass
 raise AssertionError('could not enter exact fixture value '+value)
def menu():tap(button('Przegląd cytatów (test)'));node('Przypnij aktualny odczyt')
def pin(value):
 menu();tap(exact('Przypnij aktualny odczyt'));node('Przypiąć odczyt?');node(value);tap(button('Zatwierdź dokładnie'));node('Przypięto zachowany odczyt')
def read(url,value,n):
 enter(url);tap(button('Otwórz'));node('Odczyt gotowy.');node(value);assert trace()==F.EXPECTED[:n]
def checkbox(url,expired):
 return wait_for(lambda root:next((n for n in root.iter('node') if n.get('class')=='android.widget.CheckBox' and n.get('text')==url+(' · odczyt wygasł' if expired else '') and n.get('enabled')==('false' if expired else 'true')),None),timeout=30)
def comparison_dialog():menu();tap(exact('Porównaj zachowane cytaty'));node('Porównaj cytaty bez internetu')
def compare(url1,url2,val1,val2):
 comparison_dialog();tap(checkbox(url1,False));tap(checkbox(url2,False))
 for label,v in [('Pytanie',F.QUESTION),('Tekst przed liczbą',F.BEFORE),('Jednostka',F.UNIT),('Tekst po liczbie',F.AFTER)]:enter(v,label)
 tap(button('Przejrzyj zakres'));node('Porównać wskazane cytaty?');node(url1);node(url2);assert trace()==F.EXPECTED;tap(button('Zatwierdź dokładnie'));node('Wynik przeglądu cytatów');t=node('sprzeczne deklaracje').get('text','');assert F.row(val1) in t and F.row(val2) in t and F.row(25) not in t and F.row(90) not in t and 'Prawdziwość twierdzeń niepotwierdzona.' in t;capture('pin072-compare-'+str(val1)+'-'+str(val2));tap(button('Zamknij'));assert trace()==F.EXPECTED
def choose_expired():
 menu();tap(exact('Odepnij wybrany odczyt'));node('Odepnij tylko wybrany odczyt')
 rows=[n for n in ET.fromstring(dump()).iter('node') if n.get('text','').startswith(F.A+' · ') and 'odczyt wygasł' in n.get('text','')];assert len(rows)==1
 tap(rows[0]);node('Odpiąć odczyt?');t=node(F.A).get('text','');assert 'odczyt wygasł' in t and 'Inne przypięte źródła pozostaną.' in t and trace()==F.EXPECTED
def snapshot():
 for i in range(10):
  try:
   prefs=ET.fromstring(adb('exec-out','run-as','pl.localagent.ai.bob','cat','shared_prefs/private_agent.xml'))
   history=json.loads(prefs.findtext("string[@name='chat_history']",'[]'));notes=json.loads(prefs.findtext("string[@name='personal_memory']",'[]'))
   return {'notes':notes,'pair':history[-2:]}
  except (ET.ParseError,ValueError):time.sleep(.5)
 raise AssertionError('No valid disposable prefs')
def send_local(item):
 q,e,n,fact=item
 root=ET.fromstring(dump());std=next((x for x in root.iter('node') if 'Ta wiadomość: standardowo' in x.get('text','')),None)
 if std is not None:tap(std)
 node('Ta wiadomość: lokalnie');send_exact(q);last_turn(e,submitted=q);node(e);M.verify(snapshot(),item)
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(5);assert trace()==[]
for item in M.INITIAL:send_local(item)
assert trace()==[]
# Explicit standard scope, user-authorized acquisition only.
root=ET.fromstring(dump());local=next((x for x in root.iter('node') if 'Ta wiadomość: lokalnie' in x.get('text','')),None)
if local is not None:tap(local)
node('Ta wiadomość: standardowo');tap(node('Przeglądarka Boba'));tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów');tap(button('Zatwierdź dokładnie'));node('Przegląd gotowy')
for n,(url,value) in enumerate(zip(F.URLS[:3],(25,12,50)),1):read(url,F.row(value),n);pin(F.row(value));assert trace()==F.EXPECTED[:n]
read(F.A,F.row(40),4);tap(button('WWW: standardowo'));node('WWW: lokalnie (bez nowych połączeń)');assert trace()==F.EXPECTED
comparison_dialog();checkbox(F.A,True);checkbox(F.B,False);checkbox(F.C,False);capture('pin072-expired-disabled');tap(button('Anuluj'))
choose_expired();capture('pin072-removal-cancel');tap(button('Anuluj'));assert trace()==F.EXPECTED
comparison_dialog();checkbox(F.A,True);checkbox(F.B,False);checkbox(F.C,False);tap(button('Anuluj'))
choose_expired();capture('pin072-removal-confirm');tap(button('Zatwierdź dokładnie'));node('Odpięto dokładnie wybrany odczyt.');assert trace()==F.EXPECTED
comparison_dialog();checkbox(F.B,False);checkbox(F.C,False);root=ET.fromstring(dump());assert not any(n.get('class')=='android.widget.CheckBox' and F.A in n.get('text','') for n in root.iter('node'));capture('pin072-preserved-two');tap(button('Anuluj'))
compare(F.B,F.C,12,50)
pin(F.row(40));assert trace()==F.EXPECTED
comparison_dialog();checkbox(F.A,False);checkbox(F.B,False);checkbox(F.C,False);capture('pin072-fresh-repinned');tap(button('Anuluj'))
compare(F.A,F.C,40,50)
tap(button('Otwórz'));node('Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.');assert trace()==F.EXPECTED
capture('pin072-final-local')
tap(button('Do rozmowy'));last_turn(F.row(40),submitted='Przenieś do rozmowy odczyt: '+F.A);node(F.row(40));M.verify_share(snapshot(),F.A,F.row(40));assert trace()==F.EXPECTED;capture('pin072-memory-public-share')
for item in M.AFTER_SHARE:send_local(item)
assert trace()==F.EXPECTED
tap(node('Przeglądarka Boba'));node(F.row(40));tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów');capture('pin072-memory-owner-reset');tap(button('Zatwierdź dokładnie'));node('Przegląd gotowy')
menu();tap(exact('Przypnij aktualny odczyt'));node('Nie potwierdzono operacji przeglądu.');assert trace()==F.EXPECTED;capture('pin072-memory-old-capture-held')
print('PASS actual Android UI composed local memory/browser owner, cached public share cannot authorize private correction, fresh provenance/correction verified, old review/pins held, exact four GET.',flush=True)
print('PASS actual Android UI expired source disabled, cancellation preserves all, exact single removal preserves two signed others, repin fresh already-read source locally and compare, exact four synthetic GET.',flush=True)
