"""Proposed actual disposable Android UI gate, exact typed fixture, no real device claim."""
import os,time,shlex,re
from android_controls import adb,capture,wait_for,node,tap
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity'
QUESTION='Jakie sa wymagania Tavren dotyczace pamieci i wersji?';QUERY='wymagania tavren dotyczace pamieci i wersji'
def trace():return re.findall(rb'BobTyped071QA.*?((?:SEARCH|GET) [^\r\n]+)',adb('logcat','-d','-s','BobTyped071QA:I','*:S'))
def button(text):
 def find(r):
  hits=[n for n in r.iter('node') if n.get('class')=='android.widget.Button' and n.get('enabled')=='true' and n.get('text','').casefold()==text.casefold()];return hits[0] if len(hits)==1 else None
 return wait_for(find,timeout=20)
def exact(text):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==text),None),timeout=20)
def enter(label,text):
 for i in range(6):
  try:f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('content-desc')==label),None),timeout=3);break
  except Exception:adb('shell','input','swipe','500','1500','500','850','400')
 else:raise AssertionError(label)
 tap(f)
 for i in range(0,len(text),10):adb('shell','input','text',shlex.quote(text[i:i+10].replace(' ','%s')));time.sleep(.12)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('content-desc')==label and n.get('text')==text),None),timeout=15);adb('shell','input','keyevent','4')
def enable():
 tap(node('Przeglądarka Boba'));tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów');tap(button('Zatwierdź dokładnie'));node('Przegląd gotowy')
def plan():
 tap(button('Przegląd cytatów (test)'));tap(exact('Sprawdź konkretne pola w publicznych źródłach'))
 for label,v in [('Pytanie publiczne',QUESTION),('Pole 1','Tavren pamiec'),('Jednostka 1','MiB'),('Pole 2','Tavren wersja'),('Pole 3','Tavren GPU')]:enter(label,v)
 tap(button('Przejrzyj zakres'))
adb('logcat','-c');adb('shell','am','start','-W','-n',ACT);time.sleep(5)
tap(button('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie');enable();plan();node('Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.');assert trace()==[];capture('typed071-local-held')
tap(button('Czat'));tap(button('Ta wiadomość: lokalnie (bez publicznych i zdalnych odczytów)'));node('Ta wiadomość: standardowo');enable();plan();node('Zatwierdzić dokładny publiczny zakres?');node(QUERY);node('Tavren pamiec');node('Tavren wersja');assert trace()==[];capture('typed071-review')
tap(button('Zatwierdź dokładnie'));node('Wynik przeglądu cytatów');node('Tavren pamiec: 64 MiB.');node('Tavren wersja: 2.4.0.');node('brak odczytanego dowodu');node('Prawdziwość twierdzeń niepotwierdzona.');expected=[('SEARCH '+QUERY).encode()]+[f'GET https://tavren-{i}.example.org/docs'.encode() for i in range(1,6)];assert trace()==expected;capture('typed071-result');tap(button('Zamknij'))
tap(button('Przegląd cytatów (test)'));tap(exact('Pokaż ostatni wynik pól'));node('Zachowany wynik, bez ponownego połączenia.');node('64 MiB');node('2.4.0');assert trace()==expected;capture('typed071-reopen');tap(button('Zamknij'))
print('PASS actual Android UI approved single public scope, 5 exact source GETs and one search, no local-only or repeat requests, missing field remains unknown.')
