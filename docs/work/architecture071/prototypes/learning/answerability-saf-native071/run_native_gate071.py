"""Inert QA proposal. Disposable API35 emulator only. No user files or production app.
Requires exact standalone QA APK installed by reviewed runner; no network/storage permissions.
"""
import os,subprocess,tempfile,time,json,hashlib,re,shlex,xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parent;PKG='pl.bob.safqa071';ACT=PKG+'/pl.localagent.ai.SafGateActivity071';ROOT='/sdcard/Documents/BobEvidenceQA071'
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1','explicit disposable emulator only'
def adb(*a,timeout=60,ok=True):
 r=subprocess.run(['adb',*a],capture_output=True,timeout=timeout)
 if ok:assert r.returncode==0,(a,r.returncode,r.stderr[-300:])
 return r.stdout
assert adb('get-serialno').strip().startswith(b'emulator-');assert adb('shell','getprop','ro.build.version.sdk').strip()==b'35'
installed=adb('shell','pm','path',PKG).decode().splitlines();assert len(installed)==1 and installed[0].startswith('package:')
apk_sha=os.environ.get('BOB_QA_APK_SHA256','');assert re.fullmatch('[a-f0-9]{64}',apk_sha)
assert hashlib.sha256(adb('exec-out','cat',installed[0][len('package:'):])).hexdigest()==apk_sha,'installed exact QA APK mismatch'
assert adb('shell','run-as',PKG,'sh','-c',shlex.quote('test ! -e no_backup/qa-proof.json && echo clean')).strip()==b'clean','refuse existing QA state'
assert adb('shell','sh','-c',shlex.quote(f'test ! -e {ROOT} && echo clean')).strip()==b'clean','refuse existing fixture folder'
locked=P/'assets/root-locked.json';assert hashlib.sha256(locked.read_bytes()).hexdigest()=='185d10367f150d365b5f9262327ae1ee644872b9010de735ca052e24f23488ef'
x=json.loads(locked.read_text());files={f'docs/{project}/{name}':text.encode() for project,docs in x['projects'].items() for name,text in docs.items()};assert len(files)==7
other={'token.md':b'# Synthetic denied file\nPrad: 999 A\n','.hidden/hidden.md':b'# Synthetic hidden file\nPrad: 998 A\n','image.png':b'SYNTHETIC NOT READ\n'}
size=adb('shell','wm','size').decode();m=list(re.finditer(r'([0-9]+)x([0-9]+)',size))[-1];W,H=map(int,m.groups())
def swipe(up=True):adb('shell','input','swipe',str(W//2),str(int(H*(.77 if up else .24))),str(W//2),str(int(H*(.24 if up else .77))),'300')
def dump():
 adb('shell','uiautomator','dump','/data/local/tmp/bob-safqa071.xml');return ET.fromstring(adb('exec-out','cat','/data/local/tmp/bob-safqa071.xml'))
def choose_node(text,timeout=40,scroll=False,enabled=True):
 end=time.monotonic()+timeout;n=0
 while time.monotonic()<end:
  try:
   root=dump();hits=[v for v in root.iter('node') if v.get('text','').casefold()==text.casefold() and (not enabled or v.get('enabled')=='true') and v.get('bounds')]
   if hits:return hits[0]
  except (ET.ParseError,AssertionError):pass
  if scroll and n<5:swipe(True);n+=1
  time.sleep(.5)
 raise AssertionError('missing exact UI text: '+text)
def tap_node(n):
 a,b,c,d=map(int,re.findall(r'\d+',n.get('bounds')));assert c>a and d>b;adb('shell','input','tap',str((a+c)//2),str((b+d)//2))
def tap(text,scroll=True):tap_node(choose_node(text,scroll=scroll))
def wait_status(text,timeout=240):
 end=time.monotonic()+timeout
 for _ in range(3):swipe(False)
 while time.monotonic()<end:
  try:
   root=dump();texts=[n.get('text','') for n in root.iter('node')]
   if text in texts:return
   if any(t.startswith('QA FAIL') for t in texts):raise RuntimeError('native QA app reports failure: '+str([t for t in texts if t.startswith('QA FAIL')]))
  except ET.ParseError:pass
  time.sleep(.5)
 raise AssertionError('missing exact status '+text)
def run(button,status,timeout=240):tap(button);wait_status(status,timeout)
def put(relative,data):
 assert relative in files or relative in other or relative=='docs/added.md'
 with tempfile.TemporaryDirectory() as td:
  f=Path(td)/'source';f.write_bytes(data);path=ROOT+'/'+relative;adb('shell','mkdir','-p',str(Path(path).parent));adb('push',str(f),path);assert adb('exec-out','cat',path)==data
for n,b in {**files,**other}.items():put(n,b)
adb('shell','am','start','-W','-n',ACT);wait_status('QA READY choose synthetic folder');tap('Wybierz folder QA',False)
# Actual DocumentsUI system picker. Initial URI is a hint, not permission.
# Require visible fixture folder title/entry and exact system folder confirmation.
folder=choose_node('BobEvidenceQA071',timeout=40,scroll=False);root=dump();parents={child:parent for parent in root.iter() for child in parent};matches=[v for v in root.iter('node') if v.get('text')=='BobEvidenceQA071']
# If visible as a row in the document recycler, enter it even when the parent
# folder already has an enabled Use This Folder button. Toolbar/breadcrumb is
# not itself a document row; actual app independently enforces exact root ID.
def in_list(n):
 while n in parents:
  n=parents[n]
  if 'RecyclerView' in n.get('class','') or 'ListView' in n.get('class',''):return True
 return False
rows=[v for v in matches if in_list(v)]
if rows:tap_node(rows[0]);choose_node('BobEvidenceQA071',timeout=40,scroll=False)
else:assert matches,'fixture root title absent'
tap('USE THIS FOLDER',False);tap('ALLOW',False);wait_status('QA PICKED synthetic persisted read tree')
run('Podglad plikow','QA PASS preview seven metadata only');put('docs/added.md',b'# New synthetic record\nPrad: 77 A\n');run('Zatwierdz pliki','QA HOLD approval no reads');adb('shell','rm',ROOT+'/docs/added.md')
run('Podglad plikow','QA PASS preview seven metadata only');run('Zatwierdz pliki','QA PASS approval seven no reads');run('Zbuduj indeks','QA PASS build signed 14 reads');run('Sprawdz zestaw','QA PASS cohort 5/5 exact 70 reads')
# Actual process restart and existing protected key/manifest, no new key or rebuild.
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);wait_status('QA READY persisted URI (grant not yet checked)');run('Podglad plikow','QA PASS preview seven metadata only');run('Zatwierdz pliki','QA PASS approval seven no reads');run('Otworz zapisany indeks','QA PASS reopen protected no reads');run('Sprawdz zestaw','QA PASS cohort 5/5 exact 70 reads')
# New eligible document makes previous signed complete inventory invalid before content read.
put('docs/added.md',b'# New conflicting synthetic record\nPrad: 77 A\n');run('Sprawdz HOLD','QA PASS scope HOLD no reads');adb('shell','rm',ROOT+'/docs/added.md')
# Missing old selected document, process restart, authenticated owner-only metadata forget.
removed='docs/root_a/a.md';adb('shell','rm',ROOT+'/'+removed);adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);wait_status('QA READY persisted URI (grant not yet checked)');run('Zapomnij indeks','QA PASS forget review no reads');run('Potwierdz zapomnienie','QA PASS signed forget no reads');run('Odbierz dostep QA','QA PASS actual grant revoked no reads')
# Exact synthetic bytes; deliberately removed fixture is the only expected missing source.
for n,b in {**files,**other}.items():
 if n!=removed:assert adb('exec-out','cat',ROOT+'/'+n)==b,n
assert adb('shell','sh','-c',shlex.quote(f'test ! -e {ROOT}/{removed} && echo absent')).strip()==b'absent'
raw=adb('exec-out','run-as',PKG,'cat','no_backup/qa-proof.json');assert len(raw)<49152;proof=json.loads(raw);events=[r['event'] for r in proof]
assert events.count('cohort')==2 and events.count('build')==1 and events.count('reopen')==1 and 'approval_hold' in events and 'scope_hold' in events and events[-2:]==['forgot','grant_revoked'] and 'failure' not in events
cases={q['id']:q for q in x['holdout']}
for event in proof:
 d=event['detail']
 if event['event']=='cohort':
  assert d['reads']==70 and len(d['cases'])==5
  for case in d['cases']:
   q=cases[case['id']];r=case['result'];assert case['reads']==14 and r['status']==q.get('status','document_value') and r['answer']==q['expect'] and r['truth_verified'] is False and r['execution_authority'] is False
   expected={f"docs/{q['project']}/{p}" for p in q['sources']};assert {c['path'] for c in r['citations']}==expected
   for c in r['citations']:
    source=files[c['path']];span=source[c['byte_start']:c['byte_end']];assert hashlib.sha256(source).hexdigest()==c['source_sha'] and hashlib.sha256(span).hexdigest()==c['span_sha'] and span.decode()==c['quote'] and source[:c['byte_start']].count(b'\n')+1==c['line_start']==c['line_end']
 elif event['event'] in {'preview','approve','approval_hold','scope_hold','reopen','forget_review','forgot','grant_revoked'}:assert d['reads']==0
 elif event['event']=='build':assert d['reads']==14 and d['protected_key'] is True
assert proof[-1]['detail']['persisted_read'] is False
# Emit only this known synthetic JSON to the reviewed runner; no raw UI/user DB/keystore key.
print('QA_PROOF_SHA256',hashlib.sha256(raw).hexdigest(),'BYTES',len(raw));print(raw.decode());print('PASS actual API35 persisted read SAF, AndroidKeyStore signed index/restart, five exact source cases twice, scope hold, missing-index forget and actual grant revoke')
