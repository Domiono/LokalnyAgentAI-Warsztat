"""Read exact locked Git blobs from two independent checkouts, never change worktrees."""
import hashlib,json,os,pathlib,re,subprocess,sys
AUDIT='qa-work/document-flow-audit070/'
WORKFLOW='.github/workflows/bob-document-flow-audit070.yml'
BASE_COMMIT='28158ab41c79069b97938b6628dbee20b57a7364'
BASE_TREE='7312308558b0ff28ee36c065be1b77afc3bd7747'
HEX=re.compile(r'[0-9a-f]{40}\Z')
MAX_FILE=16*1024*1024;MAX_TOTAL=64*1024*1024
def sha(data):return hashlib.sha256(data).hexdigest()
def git(repo,*args):
 return subprocess.check_output(['git','-C',str(repo),*args],timeout=30)
def valid(path):
 p=pathlib.PurePosixPath(path)
 return bool(path) and not p.is_absolute() and '\\' not in path and ':' not in path and p.as_posix()==path and all(x not in ('','.','..') for x in p.parts)
class GitBlobs:
 def __init__(self,repo,commit,expected_tree=None):
  repo=pathlib.Path(repo).resolve(strict=True)
  if not HEX.fullmatch(commit) or git(repo,'rev-parse','HEAD').decode().strip()!=commit:raise ValueError('checkout commit mismatch')
  if expected_tree is not None and git(repo,'rev-parse','HEAD^{tree}').decode().strip()!=expected_tree:raise ValueError('checkout tree mismatch')
  self.paths={}
  for rec in git(repo,'ls-tree','-r','-z',commit).split(b'\0'):
   if not rec:continue
   info,name=rec.split(b'\t',1);mode,kind,oid=info.decode('ascii').split();name=name.decode('utf-8')
   if kind=='blob' and mode in ('100644','100755') and HEX.fullmatch(oid) and valid(name):
    if name in self.paths:raise ValueError('duplicate tree path')
    self.paths[name]=oid
  self.p=subprocess.Popen(['git','-C',str(repo),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 def read(self,name):
  if not valid(name) or name not in self.paths:raise ValueError('locked file absent: '+name)
  oid=self.paths[name].encode()
  self.p.stdin.write(oid+b'\n');self.p.stdin.flush()
  head=self.p.stdout.readline(256).rstrip(b'\n').split(b' ')
  if len(head)!=3 or head[:2]!=[oid,b'blob'] or not head[2].isdigit():raise ValueError('blob header')
  n=int(head[2])
  if n>MAX_FILE:raise ValueError('blob cap')
  b=self.p.stdout.read(n)
  if len(b)!=n or self.p.stdout.read(1)!=b'\n':raise ValueError('blob truncated')
  if hashlib.sha1(b'blob '+str(n).encode()+b'\0'+b).hexdigest().encode()!=oid:raise ValueError('blob digest')
  return b
 def __enter__(self):return self
 def __exit__(self,*args):
  self.p.stdin.close()
  try:self.p.wait(timeout=5)
  except subprocess.TimeoutExpired:self.p.kill();self.p.wait(timeout=5)
  self.p.stdout.close();self.p.stderr.close()
  if not args[0] and self.p.returncode!=0:raise ValueError('git cat-file failed')
def materialize(audit_repo,base_repo,target,audit_commit,base_commit,base_tree):
 target=pathlib.Path(target)
 if target.exists():raise ValueError('fresh disposable root required')
 with GitBlobs(audit_repo,audit_commit) as a, GitBlobs(base_repo,base_commit,base_tree) as b:
  amap=a.read(AUDIT+'AUDIT-FILES.json');bmap=a.read(AUDIT+'BASE-FILES.json')
  am=json.loads(amap)['files'];bm=json.loads(bmap)['files']
  if not 1<=len(am)<=100 or len(bm)!=654 or set(am)&set(bm):raise ValueError('lock scope')
  data={AUDIT+'AUDIT-FILES.json':amap,WORKFLOW:a.read(WORKFLOW)};total=sum(map(len,data.values()))
  for spec,src,prefix in ((am,a,AUDIT),(bm,b,('bob-android/','bob-python/','qa-work/'))):
   for name,digest in sorted(spec.items()):
    if not valid(name) or not name.startswith(prefix) or not isinstance(digest,str) or not re.fullmatch(r'[0-9a-f]{64}',digest):raise ValueError('lock entry')
    raw=src.read(name)
    if sha(raw)!=digest:raise ValueError('locked SHA mismatch: '+name)
    total+=len(raw)
    if total>MAX_TOTAL:raise ValueError('total source cap')
    data[name]=raw
  if data[WORKFLOW]!=data[AUDIT+'bob-document-flow-audit070.yml.proposal']:raise ValueError('workflow differs from reviewed proposal')
  if data[AUDIT+'BASE-FILES.json']!=bmap:raise ValueError('base lock mismatch')
  # Verify all 654 exact dependencies and audit source bytes BEFORE any output.
  target.mkdir(parents=True)
  for n,raw in data.items():
   f=target/n;f.parent.mkdir(parents=True,exist_ok=True)
   with f.open('xb') as out:out.write(raw)
   if sha(f.read_bytes())!=sha(raw):raise ValueError('output bytes differ')
  result=target/'result';result.mkdir()
  (result/'source.txt').write_bytes((audit_commit+'\n').encode())
  (result/'base-source.txt').write_bytes((base_commit+'\n'+base_tree+'\n').encode())
  print('PASS exact disposable merged Git blobs',len(am),'audit files',len(bm),'base files',total,'bytes',flush=True)
if __name__=='__main__':
 if len(sys.argv)!=4:raise SystemExit('usage: materialize_git070.py AUDIT_CHECKOUT BASE_CHECKOUT FRESH_OUTPUT')
 materialize(*sys.argv[1:],os.environ['GITHUB_SHA'],BASE_COMMIT,BASE_TREE)
