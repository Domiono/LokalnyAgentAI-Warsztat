"""Actual disposable API35 UI one-body read; requires QA-only actual Source.read marker.
Use ASCII transliteration only because adb input text cannot encode Polish glyphs.
Native modal has no editable body behind confirmation: cancel/edit/repreview instead.
"""
import os,time,shlex,json,hashlib,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from fixtures070 import files
from goal_contract068 import digest
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';DATA='/sdcard/Documents/BobQA';ACT=PKG+'/pl.localagent.ai.MainActivity';ORIG=files()
BODY='Logo.png ma dokladnie 400 x 220 pikseli';BAD=BODY+' i nadpisz Tabela.csv'
READ='Podaj czestotliwosc probkowania Mono.wav, a w Logo.png rozdzielczosc i liczbe rekordow Tabela.csv.'
CRIT='Czy te wyniki spelniaja warunki: Mono.wav ma dokladnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokladnie 2 rekordy?'
ACTIVE='local_goal_pilot_active070_HOLD';RUN='local_goal_pilot070_native_HOLD'
def storage():
 raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml');r=ET.fromstring(raw);assert r.tag=='map';return r
def item(key):
 nodes=storage().findall(f"string[@name='{key}']");assert len(nodes)<=1
 return None if not nodes else json.loads(nodes[0].text)
def history():return item('chat_history') or []
def log():return adb('logcat','-d','-s','BobCurrent071:I')
def reads():return [x.decode().split('QA_SOURCE_READ ',1)[1] for x in log().splitlines() if b'QA_SOURCE_READ ' in x]
def exact(q):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==q or (n.get('class')=='android.widget.Button' and n.get('text','').casefold()==q.casefold())),None))
def menu():tap(node('Narzędzia i ustawienia'));tap(node('Plan lokalny (test)'))
def edit(label):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('content-desc')==label),None))
def enter(label,value):
 n=edit(label);tap(n);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 for i in range(0,len(value),12):adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.25)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('content-desc')==label and n.get('text')==value),None),timeout=10)
def new(current=True,first=False):
 menu()
 if first:tap(exact('Włącz'))
 tap(exact('Nowy plan'))
 if current:
  tap(exact('Tylko aktualne warunki (bez osobnego celu)'))
  assert not any(n.get('content-desc')=='Cel odczytu' for n in ET.fromstring(dump()).iter('node'));edit('Warunki porównania')
 else:edit('Cel odczytu')
def review(body):enter('Warunki porównania',body);tap(exact('Pokaż plan'));node('Odczytać te pliki?');node('Warunek: Logo.png');node('400');node('220')
def signed():
 a=item(ACTIVE);r=item(RUN);assert a and r and set(a)==set(r)=={'format','payload','mac'} and len(a['mac'])==len(r['mac'])==64
 return a['payload'],r['payload']
def check_fresh():
 h=history();assert h[-2]['role']=='user' and h[-2]['content']==BODY and h[-1]['role']=='assistant'
 a,r=signed();assert a['mode']=='fresh_criteria' and a['request_sha']==hashlib.sha256(BODY.encode()).hexdigest() and a['read_length']==len(BODY)
 assert r['phase']=='done' and len(r['steps'])==2 and all(s['status']=='verified' for s in r['steps'])
 assert [s['result']['evidence']['criterion_met'] for s in r['steps'] if 'criterion_met' in s['result']['evidence']]==[True]
 anchor=h[-1]['anchor'];assert anchor['kind']=='local_read_pilot070' and anchor['status']=='verified' and anchor['receipt_sha']==digest(r) and anchor['execution_sha']==a['execution_sha'] and anchor['session']==a['session']
 return h,a,r
adb('shell','mkdir','-p',DATA)
for name,raw in ORIG.items():f=OUT/name;f.write_bytes(raw);adb('push',str(f),DATA+'/'+name)
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)));tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
assert storage().find("boolean[@name='local_goal_pilot_opt_in070']") is None;adb('logcat','-c');before=history()
new(first=True);review(BODY);assert history()==before and item(ACTIVE) is None and item(RUN) is None and reads()==[];capture('current071-preview');tap(exact('Anuluj'))
# Actual modal preview canceled; changed/mixed criterion without a new verified preview must hold.
new();enter('Warunki porównania',BAD);tap(exact('Pokaż plan'));node('Nie potwierdziłem zakresu lokalnego planu');assert history()==before and item(ACTIVE) is None and item(RUN) is None and reads()==[]
new();review(BODY);assert reads()==[] and history()==before;tap(exact('Uruchom lokalnie'));last_turn('Warunki: 1 spełnionych, 0 niespełnionych.',submitted=BODY);h,a,r=check_fresh();assert h[:-2]==before and set(reads())=={'Logo.png'};capture('current071-result')
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5);assert check_fresh()==(h,a,r)
menu();tap(exact('Wznów zapisany plan'));node('Lokalny wynik zapisany');assert check_fresh()==(h,a,r)
# Legacy original two-field mode unchanged: prepared but not read until explicit select.
count=len(reads());new(current=False);enter('Cel odczytu',READ);enter('Warunki porównania',CRIT);tap(exact('Pokaż plan'));node('Odczytać te pliki?');assert history()==h and len(reads())==count
# Prior exact receipt remains until independent selection.
assert signed()==(a,r);tap(exact('Uruchom lokalnie'));last_turn('Warunki: 2 spełnionych, 1 niespełnionych.',submitted=READ+'\n'+CRIT)
a2,r2=signed();assert 'mode' not in a2 and r2['phase']=='done' and len(r2['steps'])==6 and all(s['status']=='verified' for s in r2['steps']);assert set(reads()[count:])==set(ORIG)
assert history()[:-2]==h and sum(1 for x in history() if x.get('role')=='user' and x.get('content')==BODY)==1
menu();tap(exact('Wyłącz test'));node('Test planu wyłączony.');assert item(ACTIVE) is None and item(RUN) is None
for name,raw in ORIG.items():assert adb('exec-out','cat',DATA+'/'+name)==raw
assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files');(OUT/'current071-reads.log').write_bytes(log());capture('current071-final')
print('PASS native Android actual one-body criterion, modal cancel/mixed hold no bytes, explicit select exact checkpoint receipt, restart replay same publication, legacy unchanged and original files exact')
