"""QA only. Exact immutable raw Git base + source-only payload + direct final product."""
import hashlib,json,os,re,subprocess,sys,contextlib,io
from pathlib import Path,PurePosixPath
BASE='60022c0f52a8b45c0b4be4b6fb82e69e92852a4a';TREE='706241ee3d2a612792960de3cec400e82e8388b4';BASE_MAP='4cff092c1e819f96a0ef562db58b0162ebcf1a201aa730a3d3f6b232c35494dd';PRODUCT_MAP='ed6e47c6eea3c54cdfcee63dd59b9c571dc7e70185b8f6bb33c04da1d6dc9ac2'
PREFIX='qa-work/axis_editor078_windows/';WF='.github/workflows/bob-axial-cylinder-editor079-windows.yml';MARKER='qa-work/axial-cylinder-editor079-windows.txt';BRANCH='refs/heads/bob/axial-cylinder-editor079-windows'
def sha(b):return hashlib.sha256(b).hexdigest()
def manifest(m):return sha((json.dumps(m,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode())
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.PIPE,timeout=90)
def delta(repo,a,b):
 raw=git(repo,'diff','--no-renames','--name-status','-z',a,b).split(b'\0');assert raw[-1]==b'' and len(raw)%2==1;out={raw[i+1].decode('utf8'):raw[i].decode('ascii') for i in range(0,len(raw)-1,2)};assert len(out)==(len(raw)-1)//2;return out
def main():
 repo=Path(os.environ['GITHUB_WORKSPACE']).resolve(strict=True);head,parent,parent_tree,parent_map=sys.argv[1:5];root=Path(os.environ['RUNNER_TEMP']).resolve(strict=True)/'bob-axis-editor078-native';scratch=root/'axis-editor078-native';exact=scratch/'exact';assert not scratch.exists() and not scratch.is_symlink();scratch.mkdir()
 event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text(encoding='utf-8-sig'));assert os.environ['GITHUB_REPOSITORY']=='Domiono/LokalnyAgentAI-Warsztat' and os.environ['GITHUB_REF']==BRANCH and os.environ['GITHUB_RUN_ATTEMPT']=='1' and event['before']==parent and event['after']==head and event['created'] is False and event['forced'] is False and event['deleted'] is False and event['repository']['private'] is False
 assert all(re.fullmatch('[a-f0-9]{40}',x) for x in (head,parent,parent_tree)) and re.fullmatch('[a-f0-9]{64}',parent_map)
 assert git(repo,'rev-parse','HEAD').decode().strip()==head and git(repo,'rev-list','--parents','-n1',head).decode().split()==[head,parent] and git(repo,'rev-list','--parents','-n1',parent).decode().split()==[parent,BASE] and git(repo,'rev-parse',parent+'^{tree}').decode().strip()==parent_tree and git(repo,'rev-parse',BASE+'^{tree}').decode().strip()==TREE
 allowed=('audit_glb.py', 'browser078.py', 'diagnostic078.py', 'emit.py', 'host-reference-expected.json', 'legacy-reference.json', 'locked-native-fixture.json', 'materialize.py', 'owner.py', 'payload/GeometryTypedPlan070.java', 'payload/SpatialAssembly075.java', 'payload/SpatialAssemblyVisual075.java', 'payload/geometry_form070.py', 'payload/gui.py', 'payload/spatial_assembly075.py', 'product-copy-map.json')
 assert delta(repo,BASE,parent)=={PREFIX+n:'A' for n in allowed} and delta(repo,parent,head)=={WF:'A',MARKER:'A'}
 old_materializer=git(repo,'cat-file','blob','HEAD:qa-work/geometry070/materialize_git_tree070.py');assert sha(old_materializer)=='5e2d0303c56c3e80448e76e25361909f332bc3ca4e43e87ca81e62de1e9cf9d4'
 ns={'__name__':'reviewed_raw_materializer'};exec(compile(old_materializer,'reviewed-raw-materializer','exec'),ns);capture=io.StringIO()
 with contextlib.redirect_stdout(capture):full=ns['materialize'](repo,exact,head)
 raw_proof=json.loads(capture.getvalue());assert raw_proof['status']=='PASS_EXACT_GIT_BLOBS' and raw_proof['head']==head and raw_proof['checkout_unchanged'] is True
 assert len(full)==5438+len(allowed)+2 and raw_proof['tracked_files']==len(full) and raw_proof['sha256_manifest']==manifest(full);pm={k:v for k,v in full.items() if k not in (WF,MARKER)};assert manifest(pm)==parent_map and len(pm)==5438+len(allowed)
 base={k:v for k,v in pm.items() if not k.startswith(PREFIX)};assert len(base)==5438 and manifest(base)==BASE_MAP
 assert base['bob-android/AndroidManifest.xml']=='0905d817ccbe1c5274027d4b80e87344b5969be6e665c7fd33dad77f95f49c08'
 assert all(sha((exact/PurePosixPath(k)).read_bytes())==v for k,v in base.items())
 qa=exact/PurePosixPath(PREFIX);changes=json.loads((qa/'product-copy-map.json').read_bytes());assert len(changes)==6;expected=dict(base)
 for n,r in changes.items():
  p=exact/PurePosixPath(n);assert n in base and sha(p.read_bytes())==r['before']==base[n]
  b=(qa/'payload'/p.name).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['after'];p.write_bytes(b);expected[n]=r['after']
 got={k:sha((exact/PurePosixPath(k)).read_bytes()) for k in base};assert got==expected and len(got)==5438 and manifest(got)==PRODUCT_MAP
 print(json.dumps({'status':'PASS_EXACT_SOURCE_OVERLAY','head':head,'parent':parent,'tree':parent_tree,'activation_tree':raw_proof['tree'],'base':BASE,'base_count':len(base),'base_map':BASE_MAP,'source_only_count':len(pm),'source_only_map':parent_map,'product_count':len(got),'product_map':PRODUCT_MAP,'full_count':len(full),'full_map':manifest(full),'qa_additions':len(allowed),'product_remote_paths_changed':0,'overlay_product_files_changed':6,'raw_git_materializer':raw_proof,'tracked_manifest_version_code':50,'tracked_manifest_version_name':'0.50'},sort_keys=True))

if __name__=='__main__':main()
