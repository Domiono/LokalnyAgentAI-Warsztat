"""One-shot exact direct final product QA. No network or Git writes."""
import hashlib,io,json,os,re,subprocess,sys,tarfile
from pathlib import Path,PurePosixPath
BASE='60022c0f52a8b45c0b4be4b6fb82e69e92852a4a';TREE='706241ee3d2a612792960de3cec400e82e8388b4';BASE_MAP='4cff092c1e819f96a0ef562db58b0162ebcf1a201aa730a3d3f6b232c35494dd';PRODUCT_MAP='ed6e47c6eea3c54cdfcee63dd59b9c571dc7e70185b8f6bb33c04da1d6dc9ac2'
PREFIX='qa-work/axis_editor078/';BRANCH='refs/heads/bob/axial-cylinder-editor079-android';MARKER='qa-work/axial-cylinder-editor079-android.txt';WF='.github/workflows/bob-axial-cylinder-editor079-android.yml'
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
 base=tree(BASE);assert len(base)==5438;raw=git('archive','--format=tar',BASE);assert len(raw)<128*1024*1024;dest.mkdir()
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
 allowed={PREFIX+n for n in ('audit_glb.py', 'cleanup.sh', 'emit.py', 'host-reference-expected.json', 'host_stream075.py', 'locked-native-fixture.json', 'materialize.py', 'native_ui.py', 'owner.py', 'payload/GeometryTypedPlan070.java', 'payload/SpatialAssembly075.java', 'payload/SpatialAssemblyVisual075.java', 'payload/geometry_form070.py', 'payload/gui.py', 'payload/spatial_assembly075.py', 'product-copy-map.json', 'verify.py')}
 assert delta(BASE,parent)=={'A\t'+n for n in allowed} and delta(parent,head)=={'A\t'+WF,'A\t'+MARKER}
 base=extract(dest);pm=dict(base);qa.mkdir()
 for n in sorted(allowed):
  b=git('cat-file','blob',parent+':'+n);assert len(b)<2*1024*1024;pm[n]=sha(b);path=qa.joinpath(*safe(n[len(PREFIX):]).parts);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
 assert len(pm)==5438+len(allowed) and digest(pm)==parent_map
 changes=json.loads((qa/'product-copy-map.json').read_bytes());assert len(changes)==6;expected=dict(base)
 for n,r in changes.items():
  p=dest.joinpath(*safe(n).parts);assert n in base and sha(p.read_bytes())==r['before']==base[n]
  b=(qa/'payload'/p.name).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['after'];p.write_bytes(b);expected[n]=r['after']
 got=hashes(dest);assert got==expected and len(got)==5438 and digest(got)==PRODUCT_MAP
 assert got['bob-android/AndroidManifest.xml']=='0905d817ccbe1c5274027d4b80e87344b5969be6e665c7fd33dad77f95f49c08'
 full=dict(pm)
 for n in (WF,MARKER):full[n]=sha(git('cat-file','blob',head+':'+n))
 exact_tree=tree(head);assert len(full)==len(exact_tree)==5438+len(allowed)+2 and set(full)==set(exact_tree)
 print(json.dumps({'status':'PASS_EXACT_SOURCE_OVERLAY','head':head,'parent':parent,'tree':parent_tree,'activation_tree':git('rev-parse',head+'^{tree}').decode().strip(),'base':BASE,'base_count':len(base),'base_map':BASE_MAP,'source_only_count':len(pm),'source_only_map':parent_map,'product_count':len(got),'product_map':PRODUCT_MAP,'full_count':len(full),'full_map':digest(full),'qa_additions':len(allowed),'product_remote_paths_changed':0,'overlay_product_files_changed':6,'tracked_manifest_version_code':50,'tracked_manifest_version_name':'0.50'},sort_keys=True))

if __name__=='__main__':main()
