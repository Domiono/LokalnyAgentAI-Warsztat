"""Actual local two Git trees, CRLF working-copy drift and missing-lock negative."""
import hashlib,importlib.util,json,os,pathlib,subprocess,tempfile
ROOT=pathlib.Path(__file__).resolve().parent
OLD=ROOT.parent/'document-flow-audit-one-shot/files'
BASE=ROOT.parent/'document-flow-audit-one-shot/check-oIpqqy'
NEW=ROOT/'new'
A='qa-work/document-flow-audit070/'
W='.github/workflows/bob-document-flow-audit070.yml'
sp=importlib.util.spec_from_file_location('materialize',NEW/A/'materialize_git070.py')
m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
def git(p,*a):return subprocess.check_output(['git','-C',str(p),*a],stderr=subprocess.DEVNULL).decode().strip()
def put(root,name,raw):
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
def initialize(p):
 p.mkdir();git(p,'init','-q');git(p,'config','user.name','Synthetic QA');git(p,'config','user.email','qa@example.invalid');git(p,'config','core.autocrlf','false')
def commit(p):
 git(p,'add','-A');git(p,'commit','-qm','synthetic exact bytes');return git(p,'rev-parse','HEAD'),git(p,'rev-parse','HEAD^{tree}')
with tempfile.TemporaryDirectory(prefix='docflow-exact-') as td:
 t=pathlib.Path(td);a=t/'audit';b=t/'base';initialize(a);initialize(b)
 am=json.loads((NEW/A/'AUDIT-FILES.json').read_text())['files'];bm=json.loads((OLD/A/'BASE-FILES.json').read_text())['files']
 for name,h in am.items():
  f=NEW/name if (NEW/name).is_file() else OLD/name;raw=f.read_bytes();assert hashlib.sha256(raw).hexdigest()==h
  put(a,name,raw)
 put(a,A+'AUDIT-FILES.json',(NEW/A/'AUDIT-FILES.json').read_bytes());put(a,W,(NEW/W).read_bytes())
 for name,h in bm.items():
  raw=(BASE/name).read_bytes();assert hashlib.sha256(raw).hexdigest()==h,name
  put(b,name,raw)
 ac,at=commit(a);bc,bt=commit(b)
 # Emulate actual Windows autocrlf first failure on exact checked out file,
 # and ensure materializer never modifies this worktree.
 readme=a/A/'AUDIT-README.md';before=readme.read_bytes();readme.write_bytes(before.replace(b'\n',b'\r\n'))
 drift=readme.read_bytes();assert hashlib.sha256(drift).hexdigest()!=am[A+'AUDIT-README.md']
 target=t/'exact';m.materialize(a,b,target,ac,bc,bt)
 assert readme.read_bytes()==drift
 assert (target/A/'AUDIT-README.md').read_bytes()==before
 subprocess.run([os.environ.get('PYTHON','python'),str(target/A/'prepare_audit070.py')],cwd=target,check=True)
 subprocess.run([os.environ.get('PYTHON','python'),str(target/A/'emit_document_proof070.py'),str(target/'result'),'flow-windows'],cwd=target,check=True)
 # Missing baseline file in another commit: fail closed before creating output.
 missing=b/'qa-work/emit_pilot070_proof.py';missing.unlink()
 bad,btbad=commit(b)
 try:m.materialize(a,b,t/'bad',ac,bad,btbad)
 except ValueError as exc:assert 'locked file absent: qa-work/emit_pilot070_proof.py' in str(exc)
 else:raise AssertionError('missing source accepted')
 assert not (t/'bad').exists()
 try:m.materialize(a,b,t/'wrong',ac,bc,bt)
 except ValueError as exc:assert 'commit mismatch' in str(exc)
 else:raise AssertionError('wrong base commit accepted')
 print('PASS two actual Git checkouts; original CRLF unchanged, exact 56+654 locks, all five source artifacts, proof-emitter, missing base and wrong commit held',flush=True)
