"""Actual injected QA app process death; never a production/release APK or physical user device."""
import os,time,subprocess,json,xml.etree.ElementTree as ET,unicodedata
from android_controls import adb,capture,node,tap,wait_for,last_turn,OUT
from android_input065 import send_exact
from fixtures070 import files
from derived_goal_fixture068 import RAW,Q
from goal_revision_fixture068 import FILES as REV
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('BOB_QA_ORPHAN_INJECT')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DATA='/sdcard/Documents/BobQA'
def item(key):
 raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml');el=ET.fromstring(raw).find(f"string[@name='{key}']")
 return None if el is None else json.loads(el.text)
def history():return item('chat_history') or []
def start(phase=None):
 adb('shell','am','force-stop',PKG);args=['shell','am','start','-W','-n',ACT]
 if phase:args+=['--es','qa_orphan070',phase]
 adb(*args);time.sleep(5)
def dead(q,key,phase):
 until=time.monotonic()+80
 while time.monotonic()<until:
  r=subprocess.run(['adb','shell','pidof',PKG],capture_output=True,timeout=10)
  if r.returncode!=0 or not r.stdout.strip():
   h=history();row=item(key)
   assert h and h[-1]['role']=='user' and h[-1]['content']==q,(q,h[-1])
   assert row and row['phase']==phase,(key,phase,row)
   return row
  time.sleep(.25)
 raise AssertionError('No real injected process death')
def send(q,expected):send_exact(q);last_turn(expected,submitted=q)
def asc(q):return ''.join(c for c in unicodedata.normalize('NFKD',q.replace('ł','l').replace('Ł','L')) if not unicodedata.combining(c))
orig={**files(),**REV,'grafika.png':RAW}
adb('shell','mkdir','-p',DATA)
for p,b in orig.items():
 f=OUT/p;f.write_bytes(b);adb('push',str(f),DATA+'/'+p)
start('png');tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
send_exact(Q);before=dead(Q,'local_artifact_receipt068','verified');mini=adb('exec-out','cat',DATA+'/mini.png')
start();send('Sprawdz zapis kopii','Sprawdziłem istniejącą kopię mini.png');assert adb('exec-out','cat',DATA+'/mini.png')==mini
assert item('local_artifact_receipt068')['spec']==before['spec'];capture('orphan070-png')
start('follow');send('Teraz zejdz do polowy rozmiaru','Proponuję nowy plik mini_32px.png')
send_exact('tak');child=dead('tak','local_artifact_receipt068','verified');out=adb('exec-out','cat',DATA+'/mini_32px.png')
start();send('Sprawdz zapis kopii','Sprawdziłem istniejącą kopię mini_32px.png');assert adb('exec-out','cat',DATA+'/mini_32px.png')==out
assert item('local_artifact_receipt068')['spec']==child['spec'];capture('orphan070-follow')
start('goal');q='Sprawdz pliki Logo.png i Mono.wav';send_exact(q);cp=dead(q,'local_goal_checkpoint068','done')
start();send('I jak idzie?','Odczytałem zapis postępu po przerwaniu poprzedniej sesji');send('Wznow plan','Odzyskałem zapisane wyniki lokalnego planu')
assert item('local_goal_checkpoint068')==cp;capture('orphan070-goal')
start('revision');q='Sprawdz Dane.csv i Broken.png';send(q,'1/2 ma odczyt');old=item('local_goal_checkpoint068')
send('Nie o to chodzilo, sprawdz Obraz2.png zamiast Broken.png','Zastąpię tylko niepotwierdzony plik Broken.png')
send_exact('Tak');revised=dead('Tak','local_goal_checkpoint068','blocked');assert revised['reports'][0]==old['reports'][0] and revised['plan_sha']!=old['plan_sha']
start();send('I jak idzie?','Odczytałem zapis postępu po przerwaniu poprzedniej sesji');send('Wznow plan','2/2 ma odczyt')
assert item('local_goal_checkpoint068')['reports'][0]==old['reports'][0];capture('orphan070-revision')
for p,b in orig.items():assert adb('exec-out','cat',DATA+'/'+p)==b
print('PASS actual Android process death after each committed PNG/follow/goal/revision journal; exact read-only recovery, prior prefix, untouched originals, no repeated write',flush=True)
