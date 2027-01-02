"""Disposable actual API35 conditional same-URL review, local-only and observed old/new bodies."""
import os,time,shlex,re,json,sys,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,wait_for,node,tap,dump
import ui_revision_fixture071 as F
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-');TRACE=Path(sys.argv[1]);assert TRACE.is_file();ACTION='Porównaj z wcześniejszym odczytem tego adresu'
def trace():return [json.loads(s) for s in TRACE.read_text().splitlines() if s]
def button(text):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.Button' and n.get('enabled')=='true' and n.get('text','').casefold()==text.casefold()),None),timeout=30)
def exact(text):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==text),None),timeout=30)
def edit(label=None):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and (label is None or n.get('content-desc')==label)),None),timeout=15)
def enter(value,label=None):
 for attempt in range(3):
  f=edit(label);tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
  for i in range(0,len(value),10):adb('shell','input','text',shlex.quote(value[i:i+10].replace(' ','%s')));time.sleep(.15)
  try:wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==value and (label is None or n.get('content-desc')==label)),None),timeout=8);adb('shell','input','keyevent','4');return
  except RuntimeError:pass
 raise AssertionError('could not enter exact fixture value '+value)
def menu():tap(button('Przegląd cytatów (test)'));node('Przypnij aktualny odczyt')
def absent(name):
 menu();root=ET.fromstring(dump());assert not any(n.get('text')==ACTION for n in root.iter('node'));assert any(n.get('text')=='Wyłącz i usuń cytaty z sesji' for n in root.iter('node'));capture(name);tap(button('Zamknij'))
def preview():
 menu();tap(exact(ACTION));node('Porównaj wcześniejszy odczyt')
 for label,v in [('Pytanie',F.QUESTION),('Tekst przed liczbą',F.BEFORE),('Jednostka',F.UNIT),('Tekst po liczbie',F.AFTER)]:enter(v,label)
 tap(button('Przejrzyj zakres'));node('Porównać dwa zachowane odczyty?');t=node(F.URL).get('text','');assert 'Przed:' in t and 'Teraz:' in t and hashlib.sha256(F.PAGES[0]).hexdigest()[:12] in t and hashlib.sha256(F.PAGES[1]).hexdigest()[:12] in t and 'Bez internetu.' in t;assert trace()==F.EXPECTED
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(5);assert trace()==[];tap(node('Przeglądarka Boba'));tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów');tap(button('Zatwierdź dokładnie'));node('Przegląd gotowy');absent('revision071-no-capture')
enter(F.URL);tap(button('Otwórz'));node('Odczyt gotowy.');node(F.OLD);assert trace()==F.EXPECTED[:1];menu();tap(exact('Przypnij aktualny odczyt'));node('Przypiąć odczyt?');node(F.OLD);tap(button('Zatwierdź dokładnie'));node('Przypięto zachowany odczyt');absent('revision071-no-new-capture')
tap(button('Otwórz'));node('Odczyt gotowy.');node(F.NEW);assert trace()==F.EXPECTED;menu();node(ACTION);capture('revision071-conditional-action');tap(button('Zamknij'))
# Same visible owner, explicit browser scope change, no leaving/reopening.
tap(button('WWW: standardowo'));node('WWW: lokalnie (bez nowych połączeń)');node('Tryb lokalny WWW i następnej wiadomości.');assert trace()==F.EXPECTED;capture('scope072-same-owner-local')
preview();capture('revision071-preview-cancel');tap(button('Anuluj'));assert trace()==F.EXPECTED;preview();capture('revision071-preview-confirm');tap(button('Zatwierdź dokładnie'));node('Porównanie wcześniejszego odczytu');t=node('różne odczytane wartości w tym samym opisie').get('text','');assert F.OLD in t and F.NEW in t and 'Nie potwierdzono prawdziwości ani kompletnej zmiany strony.' in t and '90 kg' not in t and trace()==F.EXPECTED;capture('revision071-result');tap(button('Zamknij'))
# Explicit reselecting standard is only a scope change. No automatic GET; same owner still exposes revision.
tap(button('WWW: lokalnie (bez nowych połączeń)'));node('WWW: standardowo');node('Nie uruchomiłem połączenia.');assert trace()==F.EXPECTED;menu();node(ACTION);tap(button('Zamknij'))
tap(button('WWW: standardowo'));node('WWW: lokalnie (bez nowych połączeń)');assert trace()==F.EXPECTED
tap(button('Wstecz'));node('Poprzedni odczyt, bez ponownego połączenia.');node(F.OLD);absent('revision071-cached-older');assert trace()==F.EXPECTED
tap(button('Otwórz'));node('Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.');node(F.OLD);assert trace()==F.EXPECTED;capture('scope072-local-read-held')
# Explicitly prove the intentional owner reset after leaving the browser, then a different local-only session.
tap(button('Czat'));node('Ta wiadomość: lokalnie');tap(node('Przeglądarka Boba'));node('WWW: lokalnie (bez nowych połączeń)');node(F.OLD)
tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów')
root=ET.fromstring(dump());texts=[n.get('text','') for n in root.iter('node')];assert ACTION not in texts and 'Przypnij aktualny odczyt' not in texts and trace()==F.EXPECTED;capture('revision071-owner-closed')
tap(button('Zatwierdź dokładnie'));node('Przegląd gotowy');absent('revision071-owner-new')
# The previously visible text is cached browser history, not a signed observation of this new owner.
menu();tap(exact('Przypnij aktualny odczyt'));node('Nie potwierdzono operacji przeglądu.');assert trace()==F.EXPECTED;capture('revision071-local-old-capture-held')
tap(button('Otwórz'));node('Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.');assert trace()==F.EXPECTED;capture('revision071-local-new-read-held')
absent('revision071-local-no-revision');assert trace()==F.EXPECTED
print('PASS actual Android UI same-owner local-only browser toggle, exact cancel/confirm old/new citations and zero extra GET, explicit upward/lower scope no auto request, cached history and blocked new read, owner reset on exit.',flush=True)
