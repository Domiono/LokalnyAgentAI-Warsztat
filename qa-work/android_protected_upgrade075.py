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
# Old and target APKs must have exact source pins and same disposable QA cert.
import hashlib,sys
def prefs():
 raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml')
 root=ET.fromstring(raw);assert root.tag=='map'
 return {x.get('name'):x.text if x.tag=='string' else x.get('value') for x in root if x.get('name')}
def version(n):
 raw=adb('shell','dumpsys','package',PKG).decode()
 assert re.search(r"\bversionCode="+str(n)+r"\b",raw)
def protected_snapshot():
 p=prefs()
 keys=('tree','local_goal_pilot_opt_in070','local_goal_pilot_ever070','local_goal_pilot_active070_HOLD','local_goal_pilot070_native_HOLD','chat_history')
 result={k:p[k] for k in keys};assert result[keys[1]]=='true' and result[keys[2]]=='true'
 return result,db_rows()
version(74)
adb('shell','mkdir','-p',DATA)
for p,b in ORIG.items():push(p,b)
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
one=('Glos.wav','Widok.png','Rejestr.csv');two=('Echo.wav','Kadr.png','Wiersze.csv')
r,c=plan(one,enabled=False);run_plan(r,c,'Warunki: 3 spełnionych, 0 niespełnionych.')
methods();node('Włączyć pamięć sprawdzonych metod?');tap(find_text('Włącz pamięć'));node('Pamięć sprawdzonych metod')
offer();tap(find_text('Zapamiętaj'));node('Zapamiętano sprawdzoną metodę.')
before=protected_snapshot();phase,rows=before[1];assert phase=='enabled' and len(rows)==1
rid=rows[0]['payload']['rows'][0]['id'];assert not rows[0]['payload']['rows'][0]['revoked']
assert all(n not in json.dumps(rows) for n in ORIG)
adb('shell','am','force-stop',PKG)
assert b'Success' in adb('install','-r',sys.argv[1],timeout=120)
version(75)
adb('shell','am','start','-W','-n',ACT);time.sleep(5);node('Projekt: BobQA')
assert protected_snapshot()==before
# Reopen authenticated old receipt using actual protected key, no duplicate turn.
menu('Plan lokalny (test)');tap(find_text('Wznów zapisany plan'));node('Lokalny wynik zapisany w rozmowie.')
assert protected_snapshot()==before
methods();tap(find_text('Pokaż metody projektu'));assert rid[:12] in row_label('Aktywna').get('text');tap(find_text('Zamknij'))
r,c=plan(two,expect_hint=True);assert db_rows()==before[1]
ORIG['Echo.wav']=wav(22050,2);push('Echo.wav',ORIG['Echo.wav'])
run_plan(r,c,'Warunki: 1 spełnionych, 2 niespełnionych.');last_turn('22050 Hz',submitted=r+'\n'+c)
assert db_rows()==before[1]
for p,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+p)==b
print('PASS native Android KeyStore direct 74->75: retained signed receipt and method, old source grant, fresh selected read; no automatic teach',flush=True)

# New authenticated health mode over migrated same-install KeyStore handle.
# Seeded prior comparison has no health receipt; old compare history is exact and historical.
from goal_contract068 import digest
def history():return json.loads(prefs()['chat_history'])
def signed():
 p=prefs();a=json.loads(p['local_goal_pilot_active070_HOLD']);r=json.loads(p['local_goal_pilot070_native_HOLD'])
 assert set(a)==set(r)=={'format','payload','mac'} and len(a['mac'])==len(r['mac'])==64
 return a['payload'],r['payload'],json.loads(p['chat_history'])
def restart():
 adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5);node('Projekt: BobQA')
def final():
 for _ in range(80):
  a,r,h=signed()
  if a.get('health_final_sha074')==digest(r) and h[-1]['role']=='assistant' and h[-1].get('anchor',{}).get('status')=='verified':return a,r,h
  time.sleep(.25)
 raise AssertionError('actual health final marker/history unavailable')
prior=signed();valid=ORIG['Widok.png'];push('Widok.png',b'bad PNG')
q='Sprawdz poprawnosc plikow Widok.png, Glos.wav i Rejestr.csv.'
menu('Plan lokalny (test)');tap(find_text('Odczyt bez warunków'));enter('Cel odczytu bez warunków',q);tap(find_text('Pokaż plan'))
node('Odczytać te pliki?');assert signed()==prior
tap(find_text('Uruchom lokalnie'));node('Podgląd częściowy — jeszcze nie zapisano')
pending=signed();a,r,h=pending
assert a['mode']=='exact_health074' and 'health_final_sha074' not in a
assert r['phase']=='done' and [x['status'] for x in r['steps']].count('verified')==2
assert h[:-1]==prior[2] and h[-1]['role']=='user' and h[-1]['content']==q and h[-1]['pilot074_health'] is True
assert db_rows()==before[1]
restart();menu('Plan lokalny (test)');tap(find_text('Wznów zapisany plan'));node('Podgląd częściowy — jeszcze nie zapisano')
assert signed()==pending and db_rows()==before[1]
push('Widok.png',valid)
tap(find_text('Wybierz czynność'));tap(find_text('Sprawdź ponowienie: Widok.png'));node('Potwierdź wybraną czynność');tap(find_text('Potwierdź'))
completed=final();af,rf,hf=completed
assert rf['steps'][0]['attempts']==r['steps'][0]['attempts']+1
assert rf['steps'][1:]==r['steps'][1:] and all(x['status']=='verified' for x in rf['steps'])
assert hf[:-1]==h and 'historyczne' in hf[-1]['content'] and db_rows()==before[1]
restart();menu('Plan lokalny (test)');tap(find_text('Wznów zapisany plan'));node('Wynik zapisany w rozmowie')
assert signed()==completed and db_rows()==before[1]
for n,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+n)==b
print('PASS migrated native Android protected KeyStore + bank: pending restart, failed receipt replaced once, prior observation rows unchanged, one final and immutable replay',flush=True)
