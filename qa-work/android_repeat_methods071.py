"""Actual disposable API35 UI/Keystore/private SQLite method-memory proof. No user device."""
import os,time,shlex,json,re,xml.etree.ElementTree as ET,sqlite3,tempfile,io,struct,wave,zlib
from pathlib import Path
from android_controls import adb,capture,wait_for,node,tap,last_turn,OUT
from fixtures070 import files
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';DATA='/sdcard/Documents/BobQA';ACT=PKG+'/pl.localagent.ai.MainActivity'
def wav(rate,channels):
 b=io.BytesIO()
 with wave.open(b,'wb') as w:w.setparams((channels,2,rate,4,'NONE','not compressed'));w.writeframes(struct.pack('<'+'h'*(channels*4),*([0,1,-1,0]*channels)))
 return b.getvalue()
def png(w,h):
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\0'*(w*3))*h))+chunk(b'IEND',b'')
old=files()
ORIG={'Glos.wav':old['Mono.wav'],'Widok.png':old['Logo.png'],'Rejestr.csv':old['Tabela.csv'],'Echo.wav':wav(16000,2),'Kadr.png':png(600,450),'Wiersze.csv':b'Nazwa,Cena\nA,1\nB,2\nC,3\n'}
def read_and_crit(names):
 a,b,c=names
 return f'Podaj liczbe kanalow {a}, a w {b} rozdzielczosc i liczbe kolumn {c}.',f'Czy te wyniki spelniaja warunki: {a} ma dokladnie 1 kanal i {b} ma dokladnie 400 x 220 i {c} ma dokladnie 2 kolumny?'
def push(p,b):
 f=OUT/p;f.write_bytes(b);adb('push',str(f),DATA+'/'+p)
def find_text(q):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==q or (n.get('class')=='android.widget.Button' and n.get('text','').casefold()==q.casefold())),None))
def menu(label):tap(node('Narzędzia i ustawienia'));tap(node(label))
def enter(label,value):
 for attempt in range(3):
  f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('content-desc')==label),None));tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
  for i in range(0,len(value),12):adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.25)
  try:
   wait_for(lambda r:next((n for n in r.iter('node') if n.get('content-desc')==label and n.get('text')==value),None),timeout=10);return
  except Exception:capture('method-input-'+str(attempt))
 raise AssertionError('exact edit field failed')
def plan(names,enabled=True,expect_hint=False):
 menu('Plan lokalny (test)')
 if not enabled:tap(find_text('Włącz'))
 tap(find_text('Nowy plan'));r,c=read_and_crit(names);enter('Cel odczytu',r);enter('Warunki porównania',c);tap(find_text('Pokaż plan'))
 node('Odczytać te pliki?')
 if expect_hint:node('Zapamiętana sprawdzona metoda.')
 else:
  # Read actual shown dialog and ensure no prior-method note.
  from android_controls import dump
  assert 'Zapamiętana sprawdzona metoda.' not in dump()
 return r,c
def run_plan(r,c,expected):tap(find_text('Uruchom lokalnie'));last_turn(expected,submitted=r+'\n'+c)
def db_rows():
 raw=adb('exec-out','run-as',PKG,'cat','no_backup/bob-experience070.sqlite')
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)/'qa.sqlite';p.write_bytes(raw)
  db=sqlite3.connect(p)
  try:
   rows=db.execute('SELECT sealed FROM bob_experience_bank070').fetchall();state=db.execute('SELECT phase FROM experience_device070 WHERE id=1').fetchone()
   return state[0] if state else 'disabled',[json.loads(x[0]) for x in rows]
  finally:db.close()
def methods():menu('Pamięć metod (test)')
def offer():tap(find_text('Zapamiętaj ostatnią sprawdzoną metodę'));node('Zapamiętać tę sprawdzoną metodę?')
def row_label(status):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').startswith('Metoda ') and n.get('text','').endswith(status)),None))
adb('shell','mkdir','-p',DATA)
for p,b in ORIG.items():push(p,b)
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
one=('Glos.wav','Widok.png','Rejestr.csv');two=('Echo.wav','Kadr.png','Wiersze.csv')
r,c=plan(one,enabled=False);run_plan(r,c,'Warunki: 3 spełnionych, 0 niespełnionych.')
# Explicit bank opt-in then reject changed actual receipt before learning.
methods();node('Włączyć pamięć sprawdzonych metod?');tap(find_text('Włącz pamięć'));node('Pamięć sprawdzonych metod')
offer();push('Glos.wav',wav(22050,1));tap(find_text('Zapamiętaj'));node('Nie zapamiętano: wynik lub zakres nie jest aktualny.')
assert db_rows()==('enabled',[])
push('Glos.wav',ORIG['Glos.wav']);methods();offer();tap(find_text('Zapamiętaj'));node('Zapamiętano sprawdzoną metodę.')
phase,rows=db_rows();assert phase=='enabled' and len(rows)==1
bank=rows[0];assert set(bank)=={'format','payload','mac'}
payload=bank['payload'];assert len(payload['rows'])==1 and not payload['rows'][0]['revoked']
rid=payload['rows'][0]['id'];assert len(rid)==64
for p in ORIG:assert p not in json.dumps(bank)
assert '8000 Hz' not in json.dumps(bank)
capture('methods070-saved')
# Exact persisted native protected bank after restart; method only current project.
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5)
methods();tap(find_text('Pokaż metody projektu'));label=row_label('Aktywna');assert rid[:12] in label.get('text');capture('methods070-restarted')
tap(find_text('Zamknij'))
# New independent current plan. Prior annotation gives no dispatch; user still approves exact scope.
r,c=plan(two,expect_hint=True);assert db_rows()[1]==rows;ORIG['Echo.wav']=wav(22050,2);push('Echo.wav',ORIG['Echo.wav'])
run_plan(r,c,'Warunki: 1 spełnionych, 2 niespełnionych.')
last_turn('22050 Hz',submitted=r+'\n'+c);capture('methods070-fresh')
# A second independently verified run of the same role must replace, not duplicate.
methods();offer();tap(find_text('Zapamiętaj'));node('Zapamiętano sprawdzoną metodę.')
phase,repeated=db_rows();assert phase=='enabled' and len(repeated)==1
now_rows=repeated[0]['payload']['rows'];assert len(now_rows)==1 and not now_rows[0]['revoked']
newid=now_rows[0]['id'];assert newid!=rid and len(newid)==64
capture('methods071-repeat-saved')
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5)
methods();tap(find_text('Pokaż metody projektu'));assert newid[:12] in row_label('Aktywna').get('text');tap(find_text('Zamknij'))
r,c=plan(one,expect_hint=True);assert db_rows()[1]==repeated;tap(find_text('Anuluj'))
capture('methods071-repeat-advisory')
print('PASS 071 repeated independently verified method coalesced, actual persisted advisory after restart',flush=True)
# Exact user selected revocation and no prior advice afterward.
methods();tap(find_text('Pokaż metody projektu'));tap(row_label('Aktywna'));tap(find_text('Wyłącz metodę'));tap(find_text('Potwierdź'));node('Zmieniono pamięć metod.')
assert db_rows()[1][0]['payload']['rows'][0]['revoked']
r,c=plan(two,expect_hint=False);tap(find_text('Anuluj'))
r,c=plan(one,expect_hint=False);run_plan(r,c,'Warunki: 3 spełnionych, 0 niespełnionych.')
methods();offer();tap(find_text('Zapamiętaj'));node('Nie zapamiętano: wynik lub zakres nie jest aktualny.')
assert db_rows()[1][0]['payload']['rows'][0]['revoked']
print('PASS 071 actual revoked exact method not re-enabled by later verified explicit teach',flush=True)
methods();tap(find_text('Pokaż metody projektu'));row_label('Wyłączona');tap(find_text('Zamknij'))
methods();tap(find_text('Usuń wszystkie metody z urządzenia'));node('Usunąć wszystkie metody z tego urządzenia?');tap(find_text('Usuń metody'));node('Usunięto pamięć metod urządzenia.')
assert db_rows()==('disabled',[]);capture('methods070-erased')
# Pilot key/signed local read still works after device method erase.
r,c=plan(one);run_plan(r,c,'Warunki: 3 spełnionych, 0 niespełnionych.')
for p,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+p)==b
print('PASS native Android KeyStore/private SQLite method lifecycle, stale source held, signed restart, advisory only/fresh second, revoke/erase and surviving read pilot',flush=True)
