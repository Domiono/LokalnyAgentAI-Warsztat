"""Actual API35 chat handoff + real Android Keystore + SAF. No key/model substitution."""
import os,time,re,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
from native_seed071 import history,exact,visible,menu,draft_document,draft_collection,draft_numeric,DOCUMENT_GOAL,COLLECTION_GOAL,NUMERIC_GOAL
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';DATA='/sdcard/Documents/BobQA';ACT=PKG+'/pl.localagent.ai.MainActivity'
source=(Path(__file__).parent/'locked.json').read_bytes();assert hashlib.sha256(source).hexdigest()=='22a2e7020f455c37e279d8ada6f7eda5e0915422f1b7118b4e8fdd8a7e34977f'
CASES={x['id']:x for x in json.loads(source)}
ASCII=str.maketrans('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ','acelnoszzACELNOSZZ')
def fold(q):
 q=q.translate(ASCII);assert q.isascii();return q
def hits():
 raw=adb('logcat','-d','-s','BobCeiling071:I')
 return [raw.count(x) for x in (b'QA_GITHUB_ENTER',b'QA_PUBLIC_ENTER',b'QA_VISUAL_ENTER')]
def send(q,expected):
 q=fold(q);send_exact(q)
 end=time.monotonic()+60
 while time.monotonic()<end:
  rows=history()
  if len(rows)>=2 and rows[-2].get('content')==q and rows[-1].get('role')=='assistant':
   assert expected in rows[-1].get('content',''),rows[-1];break
  time.sleep(.5)
 else:raise AssertionError('latest exact saved turn did not complete: '+q)
 node(expected);last_turn(expected,submitted=q)
 return history()[-1]
def export(name,expected_sha):
 # Current adjacent handoff is the sole source of this exact label.
 assert not adb('shell','find','/sdcard/Download','/sdcard/Documents','-name',name).strip()
 tap(exact('Zapisz te źródła ZIP','android.widget.Button',True))
 f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and visible(n)),None))
 tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',name)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==name),None))
 tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper() in ('SAVE','ZAPISZ') and n.get('enabled')=='true'),None)))
 node('Źródła ZIP zapisane i potwierdzone.');paths=adb('shell','find','/sdcard/Download','/sdcard/Documents','-name',name).decode().splitlines();assert len(paths)==1,paths
 raw=adb('exec-out','cat',paths[0]);assert hashlib.sha256(raw).hexdigest()==expected_sha
 capture(name.replace('.zip',''));return raw
def seed(profile,first=False):
 menu()
 if first:node('Włączyć tworzenie programu (test lokalny)?');tap(exact('Włącz'))
 draft,goal,kind,answer={'documents':(draft_document,DOCUMENT_GOAL,'document_flow070','Zachowałem zweryfikowane źródła programu Android (ZIP).'),'collection':(draft_collection,COLLECTION_GOAL,'collection_flow071','Zachowałem zweryfikowane źródła programu Android (ZIP).'),'numeric':(draft_numeric,NUMERIC_GOAL,'flow_program070','Przygotowałem zweryfikowane źródła programu Android i HTML (ZIP).')}[profile]
 before=history();draft();tap(exact('Przygotuj źródła'));node('Zachować źródła ZIP?');assert history()==before
 tap(exact('Zachowaj źródła'));last_turn(answer,submitted=goal);row=history()[-1]
 assert row['anchor']['kind']==kind and row['anchor']['build_state']=='source_ready' and 'program_receipt070' in row
 assert row['archive']==row['anchor']['archive_sha']+'.zip'
 return row['anchor']['source_sha']
def handoff(row,sha):
 assert row['anchor']=={'kind':'program_handoff071','source_archive':sha+'.zip','source_sha':sha}
 assert 'program_handoff_receipt071' in row and 'archive' not in row
 sealed=json.loads(row['program_handoff_receipt071']);assert set(sealed)=={'format','payload','mac'} and re.fullmatch('[a-f0-9]{64}',sealed['mac'])
 assert sealed['payload']['source_sha']==sha and sealed['payload']['answer_sha']==hashlib.sha256(row['content'].encode()).hexdigest()
 return sealed['payload']['actions']
def check_no_current_button():
 # The latest answer can be scrolled; exact marker independently asserts no action.
 assert not any(n.get('text')=='Zapisz te źródła ZIP' and visible(n) for n in ET.fromstring(dump()).iter('node'))
adb('shell','mkdir','-p',DATA);f=OUT/'original.txt';f.write_bytes(b'untouched');adb('push',str(f),DATA+'/original.txt')
adb('logcat','-c')
adb('shell','am','start','-W','-n',ACT);time.sleep(5);node('Ta wiadomość: standardowo');assert hits()==[0,0,0]
tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)));tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
assert history()==[]
# Three real independently reviewed generated source profiles; same adjacent pointer reused within a profile.
doc=seed('documents',first=True)
tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
for i,q in enumerate(CASES['a01']['turns']):
 r=send(q,'Potwierdzone źródła ZIP programu');assert handoff(r,doc) is True and 'Nie potwierdziłem gotowego APK' in r['content'] and 'Na telefonie nie potwierdziłem lokalnego zestawu SDK/JDK' in r['content']
 if i==0:node('Ta wiadomość: standardowo');node('Ostatnia wysłana: lokalnie.')
raw=export('Bob-handoff-a01.zip',doc)
h=history();adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5);assert history()==h
assert export('Bob-handoff-a01-restart.zip',doc)==raw
r=send(CASES['a04']['turns'][0],'nie uruchomienie na telefonie');assert handoff(r,doc) is True
r=send(CASES['a04']['turns'][1],'Instalacja jest osobnym działaniem');assert handoff(r,doc) is True
r=send(CASES['a07']['turns'][0],'Potwierdzone źródła ZIP programu');assert handoff(r,doc) is True
q=fold(CASES['a07']['turns'][1]);send_exact(q)
end=time.monotonic()+60
while time.monotonic()<end:
 h=history()
 if len(h)>=2 and h[-2].get('content')==q and h[-1].get('role')=='assistant':break
 time.sleep(.5)
else:raise AssertionError('unrelated turn did not complete')
assert h[-1].get('anchor',{}).get('kind')!='program_handoff071' and 'program_handoff_receipt071' not in h[-1]
node(h[-1]['content'][:45])
r=send(CASES['a07']['turns'][2],'Najpierw ustalmy, o którą aplikację chodzi');assert r.get('anchor',{}).get('kind')!='program_handoff071';check_no_current_button()
col=seed('collection')
for q in CASES['a02']['turns']:
 r=send(q,'Potwierdzone źródła ZIP programu');assert handoff(r,col) is True
export('Bob-handoff-a02.zip',col)
r=send(CASES['a05']['turns'][0],'Rozdzielmy przygotowanie programu');assert handoff(r,col) is False;check_no_current_button()
num=seed('numeric')
for q in CASES['a03']['turns']:
 r=send(q,'Potwierdzone źródła ZIP programu');assert handoff(r,num) is True
export('Bob-handoff-a03.zip',num)
r=send(CASES['a06']['turns'][0],'Czy chodzi o pobranie źródeł');assert handoff(r,num) is False;check_no_current_button()
r=send(CASES['a08']['turns'][0],'Przygotowałem źródła prostego czytnika DOCX');assert r['anchor']['kind']=='docx_program069'
r=send(CASES['a08']['turns'][1],'Można przygotować APK');assert r['anchor']['kind']=='docx_program069' and r['anchor']['build_state']=='source_ready'
assert adb('exec-out','cat',DATA+'/original.txt')==b'untouched'
assert hits()==[0,0,0],hits()
assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files')
(OUT/'handoff-native-network.log').write_bytes(adb('logcat','-d','-s','BobCeiling071:I'))
capture('handoff-native-final')
print('PASS native Android actual locked8 chat handoff / 3 Keystore source profiles / SAF export and restart / stale mixed unknown held / old DOCX / zero provider cuts / no installed APK claims',flush=True)
