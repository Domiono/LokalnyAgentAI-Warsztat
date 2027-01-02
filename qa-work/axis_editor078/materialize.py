"""One-shot reviewed source-only overlay. No network or Git writes."""
import hashlib,io,json,os,re,subprocess,sys,tarfile
from pathlib import Path,PurePosixPath
BASE='2c750f51aa34ff6533d82eca106bad0a263cc271';TREE='cf7af867c21ff14112583c1f0c2e18eaa8296e67';BASE_MAP='0c1df4f88250dc8969d0dabc73027b3b555379165f3a3bd039f7499858954608';OVERLAY_MAP='7feb870724975cfe94af9dba1fff16e2c819e0fe81f14cfdbef2c657c82ab9a4'
PREFIX='qa-work/axis_editor078/';BRANCH='refs/heads/bob/axis-editor078-native-probe';MARKER='qa-work/axis-editor078-native-probe.txt';WF='.github/workflows/bob-axis-editor078-native-probe.yml'
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(m):return sha((json.dumps(m,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode())
def safe(n):
 p=PurePosixPath(n);assert p.as_posix()==n and not p.is_absolute() and all(x not in ('','.','..') and ':' not in x and '\\' not in x for x in p.parts);return p
def git(*a):return subprocess.check_output(['git',*a],timeout=90)
def tree(ref):
 m={}
 for row in git('ls-tree','-r','-z',ref).split(b'\0'):
  if not row:continue
  info,n=row.split(b'\t',1);mode,kind,oid=info.decode('ascii').split();n=n.decode();safe(n);assert n not in m and kind=='blob' and mode in ('100644','100755') and re.fullmatch('[a-f0-9]{40}',oid);m[n]=oid
 return m
def hashes(root):
 m={}
 for f in root.rglob('*'):
  assert not f.is_symlink()
  if f.is_file():m[f.relative_to(root).as_posix()]=sha(f.read_bytes())
 return m
def delta(a,b):
 return set(git('diff','--name-status','--no-renames',a,b).decode().splitlines())
def extract(dest):
 base=tree(BASE);assert len(base)==5437;raw=git('archive','--format=tar',BASE);assert len(raw)<128*1024*1024;dest.mkdir()
 with tarfile.open(fileobj=io.BytesIO(raw)) as t:
  for member in t.getmembers():
   n=member.name.rstrip('/');p=dest.joinpath(*safe(n).parts)
   if member.isdir():p.mkdir(parents=True,exist_ok=True);continue
   assert member.isfile() and n in base and member.size<=32*1024*1024 and not p.exists();b=t.extractfile(member).read();assert len(b)==member.size and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==base[n];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o755 if member.mode&0o100 else 0o644)
 got=hashes(dest);assert set(got)==set(base) and digest(got)==BASE_MAP;return got
def main():
 dest=Path(sys.argv[1]);head,parent,parent_tree,parent_map=sys.argv[2:6];qa=Path(sys.argv[6]);assert not dest.exists() and not qa.exists() and dest.parent==qa.parent and dest.parent.is_dir()
 assert all(re.fullmatch('[a-f0-9]{40}',v) for v in (head,parent,parent_tree)) and re.fullmatch('[a-f0-9]{64}',parent_map)
 e=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_bytes());assert os.environ['GITHUB_REPOSITORY']=='Domiono/LokalnyAgentAI-Warsztat' and os.environ['GITHUB_REF']==BRANCH and os.environ['GITHUB_RUN_ATTEMPT']=='1' and e['before']==parent and e['after']==head and e['ref']==BRANCH and e['forced'] is False and e['created'] is False and e['deleted'] is False and e['repository']['private'] is False
 assert git('rev-parse','HEAD').decode().strip()==head and git('rev-list','--parents','-n1',head).decode().split()==[head,parent] and git('rev-list','--parents','-n1',parent).decode().split()==[parent,BASE] and git('rev-parse',parent+'^{tree}').decode().strip()==parent_tree and git('rev-parse',BASE+'^{tree}').decode().strip()==TREE
 allowed={PREFIX+n for n in ('audit_glb.py', 'cleanup.sh', 'emit.py', 'host-reference-expected.json', 'host_stream075.py', 'locked-native-fixture.json', 'materialize.py', 'native_ui.py', 'owner.py', 'payload/GeometryTypedPlan070.java.patch', 'payload/SpatialAssembly075.java.patch', 'payload/SpatialAssemblyVisual075.java.patch', 'payload/geometry_form070.py.patch', 'payload/gui.py.patch', 'payload/spatial_assembly075.py.patch', 'product-copy-map.json', 'verify.py')}
 assert delta(BASE,parent)=={'A\t'+n for n in allowed} and delta(parent,head)=={'A\t'+WF,'A\t'+MARKER}
 base=extract(dest);pm=dict(base);qa.mkdir()
 for n in sorted(allowed):
  b=git('cat-file','blob',parent+':'+n);assert len(b)<2*1024*1024;pm[n]=sha(b);path=qa.joinpath(*safe(n[len(PREFIX):]).parts);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
 assert len(pm)==5454 and digest(pm)==parent_map
 changes=json.loads((qa/'product-copy-map.json').read_bytes());assert len(changes)==6;expected=dict(base)
 for n,r in changes.items():
  p=dest.joinpath(*safe(n).parts);assert n in base and sha(p.read_bytes())==r['before']==base[n]
  patch=qa/'payload'/(p.name+'.patch');subprocess.run(['patch','--batch','--forward','--fuzz=0','-p1','-i',str(patch.resolve())],cwd=dest,check=True,timeout=30,stdout=subprocess.PIPE)
  assert len(p.read_bytes())==r['bytes'] and sha(p.read_bytes())==r['after'];expected[n]=r['after']
 got=hashes(dest);assert got==expected and len(got)==5437 and digest(got)==OVERLAY_MAP
 print(json.dumps({'status':'PASS_EXACT_SOURCE_OVERLAY','head':head,'parent':parent,'tree':parent_tree,'base':BASE,'base_count':len(base),'base_map':BASE_MAP,'source_only_count':len(pm),'source_only_map':parent_map,'overlay_count':len(got),'overlay_map':OVERLAY_MAP,'qa_additions':len(allowed),'product_remote_paths_changed':0},sort_keys=True))
if __name__=='__main__':main()
