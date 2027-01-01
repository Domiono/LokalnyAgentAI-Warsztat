"""Proposed actual disposable Android UI gate; no emulator result claimed by author."""
import os,time,shlex,re
from android_controls import adb,capture,wait_for,node,tap
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';ROOT='https://docs.example.org/manual/';A=ROOT+'guide.html';B=ROOT+'reference.html';C='https://other.example.org/guide.html'
def trace():return re.findall(rb'BobBrowser071QA.*?GET (https://[^ \r\n]+)',adb('logcat','-d','-s','BobBrowser071QA:I','*:S'))
def button(text):
 def find(r):
  hits=[n for n in r.iter('node') if n.get('class')=='android.widget.Button' and n.get('enabled')=='true' and n.get('text','').casefold()==text.casefold()];return hits[0] if len(hits)==1 else None
 return wait_for(find,timeout=20)
def value(text):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==text),None),timeout=20)
def enter(label,text):
 for i in range(6):
  try:f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and (n.get('content-desc')==label or n.get('text')==label)),None),timeout=3);break
  except Exception:adb('shell','input','swipe','500','1500','500','850','400')
 else:raise AssertionError(label)
 tap(f);adb('shell','input','keyevent','123')
 for _ in range(len(f.get('text',''))):
  if f.get('text')==label:break
  adb('shell','input','keyevent','67')
 for i in range(0,len(text),12):adb('shell','input','text',shlex.quote(text[i:i+12].replace(' ','%s')));time.sleep(.1)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==text),None),timeout=15);adb('shell','input','keyevent','4')
def menu(item):tap(button('Przegląd cytatów (test)'));tap(value(item))
def enter_address(url):
 # Browser render retains its previous address. Unlike dialog labels, this
 # current field text is a value to replace, NOT an empty-field hint.
 assert url.isascii() and len(url)<=1000 and not any(ch.isspace() for ch in url)
 hint='Adres lub hasło do wyszukania'
 def field(r):
  hits=[n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.EditText']
  return hits[0] if len(hits)==1 else None
 def value_is(r,values):
  f=field(r);return f if f is not None and f.get('text','') in values else None
 f=wait_for(field,timeout=15);tap(f);time.sleep(.4)
 adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');time.sleep(.4)
 f=wait_for(field,timeout=10);current=f.get('text','')
 if current not in ('',hint):
  assert len(current)<=1000
  adb('shell','input','keyevent','123')
  # If select-all did not act, clear the actual freshly observed value.
  adb('shell','input','keyevent',*(['67']*(len(current)+1)));time.sleep(.5)
 wait_for(lambda r:value_is(r,('',hint)),timeout=15)
 for i in range(0,len(url),12):adb('shell','input','text',shlex.quote(url[i:i+12]));time.sleep(.1)
 wait_for(lambda r:value_is(r,(url,)),timeout=15);adb('shell','input','keyevent','4')
 # Make sure the same exact browser address remains after keyboard dismissal.
 wait_for(lambda r:value_is(r,(url,)),timeout=15)
def open_url(url):
 enter_address(url);tap(button('Otwórz'));node('Odczyt gotowy. Możesz jawnie przypiąć zachowane cytaty.');
def pin(url):
 menu('Przypnij aktualny odczyt');node(url);tap(button('Zatwierdź dokładnie'));node('Przypięto zachowany odczyt');
def links(which,symbol,phrase):
 menu('Wskaż sekcje dokumentacji');enter('Publiczny katalog dokumentacji HTTPS kończący się /',ROOT);tap(button('Przejrzyj sekcje'));node('Wybierz dokładną sekcję');tap(node(which));enter('Symbol z dokumentacji',symbol);enter('Dokładny fragment do sprawdzenia',phrase);tap(button('Przejrzyj zakres'));node('Zatwierdzić dokładną sekcję?')
adb('logcat','-c');adb('shell','am','start','-W','-n',ACT);time.sleep(5);tap(node('Przeglądarka Boba'));tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów');tap(button('Zatwierdź dokładnie'));node('Przegląd gotowy');assert trace()==[]
open_url(A);pin(A);assert trace()==[A.encode()]
links('DrawBand reference','DrawBand','local contour');node(A+'#DrawBand');node('Bez nowego połączenia.');capture('browser071-local-review');assert trace()==[A.encode()];tap(button('Zatwierdź dokładnie'));node('Wynik przeglądu cytatów');node('DrawBand uses a local contour.');node('odczytany kontekst');node('Prawdziwość twierdzeń niepotwierdzona.');assert trace()==[A.encode()];tap(button('Zamknij'))
links('LayerDock reference','LayerDock','Never observed.');node(B+'#LayerDock');node('Jeden publiczny odczyt.');capture('browser071-cross-review');assert trace()==[A.encode()];tap(button('Zatwierdź dokładnie'));node('Wynik przeglądu cytatów');node('LayerDock handles a bounded buffer.');node('brak odczytanego dowodu');assert trace()==[A.encode(),B.encode()];capture('browser071-cross-result');tap(button('Zamknij'))
open_url(C);pin(C);menu('Porównaj zachowane cytaty');tap(node('Wybierz źródło '+A));tap(node('Wybierz źródło '+C));
for label,v in [('Pytanie','Porownaj mase Noro.'),('Dokładny fragment','Nieodczytane wymaganie'),('Tekst przed liczbą','Masa Noro wynosi'),('Jednostka','kg'),('Tekst po liczbie','w obudowie.')]:enter(label,v)
tap(button('Przejrzyj zakres'));node('Porównać wskazane cytaty?');node(A);node(C);assert trace()==[A.encode(),B.encode(),C.encode()];tap(button('Zatwierdź dokładnie'));node('sprzeczne deklaracje');node('5 kg');node('7 kg');node('brak odczytanego dowodu');node('Prawdziwość twierdzeń niepotwierdzona.');capture('browser071-conflict');assert trace()==[A.encode(),B.encode(),C.encode()];tap(button('Zamknij'))
menu('Wyłącz i usuń cytaty z sesji');tap(button('Zatwierdź dokładnie'));node('Przegląd zakończony');node('7 kg');assert trace()==[A.encode(),B.encode(),C.encode()]
print('PASS actual Android UI approved exact document sections, local no GET, one cross-page GET, historical conflict, no hidden evidence, preserved legacy text. Synthetic fixture.')
