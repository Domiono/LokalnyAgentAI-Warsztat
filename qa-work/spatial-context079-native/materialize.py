"""Exact direct stage1 source-only additions then 2A activation; use trusted raw Git materializer, never edit checkout."""
import hashlib,json,os,re,sys,subprocess,contextlib,io
from pathlib import Path,PurePosixPath
BASE_MAP='18c0718bd9a95e1ffcef477d819b1e83cc34dec28b8ea7dd6d4b87558182f60d';PRODUCT_MAP='30bd8067dd4cea30d1047ceb3e1fc13d50ce95d912ccb99d4720ff8b79e1255d'
PREFIX='qa-work/spatial-context079-native/';COPY='98e348523a63507d5d971f954a1a5f3d7478390548928902f1bd4377c9c11faa';FREEZE='421855aa6978bf728a47c82ca030e00db2bfe581b54da11b41a5363f239ffcdd'
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(m):return sha((json.dumps(m,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())
def git(*a):return subprocess.check_output(['git',*a],timeout=90,stderr=subprocess.PIPE)
def delta(a,b):
 raw=git('diff','--name-status','--no-renames','-z',a,b).split(b'\0');assert raw[-1]==b'' and len(raw)%2==1;d={raw[i+1].decode():raw[i].decode('ascii') for i in range(0,len(raw)-1,2)};assert len(d)==(len(raw)-1)//2;return d
def safe(s):
 p=PurePosixPath(s);assert p.as_posix()==s and not p.is_absolute() and all(x not in ('','.','..') and ':' not in x and '\\' not in x for x in p.parts);return p

def main():
 platform,dest,head,parent,parent_tree,base,base_tree,parent_map=sys.argv[1:];assert platform in ('android','windows') and all(re.fullmatch('[a-f0-9]{40}',x) for x in (head,parent,parent_tree,base,base_tree)) and re.fullmatch('[a-f0-9]{64}',parent_map)
 assert platform=='android';branch='refs/heads/bob/spatial-context079-android-case-probe';wf='.github/workflows/bob-spatial-context079-android-case.yml';marker='qa-work/spatial-context079-android-case-probe.txt';e=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_bytes());repo=Path(os.environ['GITHUB_WORKSPACE']).resolve(strict=True);assert Path.cwd().resolve()==repo
 assert os.environ['GITHUB_REPOSITORY']=='Domiono/LokalnyAgentAI-Warsztat' and os.environ['GITHUB_REF']==branch and os.environ['GITHUB_RUN_ATTEMPT']=='1' and e['before']==parent and e['after']==head and e['ref']==branch and e['forced'] is False and e['created'] is False and e['deleted'] is False and e['repository']['private'] is False
 assert git('rev-parse','HEAD').decode().strip()==head and git('rev-list','--parents','-n1',head).decode().split()==[head,parent] and git('rev-list','--parents','-n1',parent).decode().split()==[parent,base] and git('rev-parse',parent+'^{tree}').decode().strip()==parent_tree and git('rev-parse',base+'^{tree}').decode().strip()==base_tree
 allowed={PREFIX+n for n in ('android/host_stream_zero079.py','android/native_context079.py','windows/browser_context079.py','locked-fixture.json','product-copy-map.json','product-freeze-manifest.json','payload/bob-android/src/pl/localagent/ai/GeometryPilotAndroid070.java','payload/bob-android/src/pl/localagent/ai/MainActivity.java','payload/bob-android/src/pl/localagent/ai/SpatialAssemblyVisual075.java','payload/bob-android/src/pl/localagent/ai/SpatialContext079.java','payload/bob-python/geometry_gui070.py','payload/bob-python/gui.py','materialize.py','owner.py','cleanup.sh','emit.py','run_visible.py')}
 assert delta(base,parent)=={n:'A' for n in allowed} and delta(parent,head)=={wf:'A',marker:'A'}
 raw=git('cat-file','blob',head+':qa-work/geometry070/materialize_git_tree070.py');assert sha(raw)=='5e2d0303c56c3e80448e76e25361909f332bc3ca4e43e87ca81e62de1e9cf9d4';ns={'__name__':'reviewed_git_materializer'};exec(compile(raw,'reviewed_git_materializer','exec'),ns);buf=io.StringIO();dest=Path(dest)
 with contextlib.redirect_stdout(buf):full=ns['materialize'](repo,dest,head)
 proof=json.loads(buf.getvalue());assert proof['status']=='PASS_EXACT_GIT_BLOBS' and proof['head']==head and proof['checkout_unchanged'] is True and proof['tracked_files']==len(full)==5459 and proof['sha256_manifest']==digest(full)
 pm={k:v for k,v in full.items() if k not in (wf,marker)};assert len(pm)==5457 and digest(pm)==parent_map
 baseline={k:v for k,v in pm.items() if not k.startswith(PREFIX)};assert len(baseline)==5440 and digest(baseline)==BASE_MAP and baseline['bob-android/AndroidManifest.xml']=='0905d817ccbe1c5274027d4b80e87344b5969be6e665c7fd33dad77f95f49c08'
 qa=dest/safe(PREFIX.rstrip('/'));copy=(qa/'product-copy-map.json').read_bytes();assert sha(copy)==COPY and sha((qa/'product-freeze-manifest.json').read_bytes())==FREEZE;changes=json.loads(copy);assert len(changes)==6 and sum(x['type']=='A' for x in changes)==1;want=dict(baseline)
 for r in changes:
  n=r['path'];p=dest/safe(n);assert r['mode']=='100644' and (r['type']=='M' and n in baseline and sha(p.read_bytes())==r['before_sha256']==baseline[n] or r['type']=='A' and n not in baseline and r['before_sha256'] is None and not p.exists() and not p.is_symlink())
  b=(qa/'payload'/safe(n)).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['after_sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob_sha'];p.write_bytes(b);want[n]=r['after_sha256']
 got={k:sha((dest/safe(k)).read_bytes()) for k in want};assert got==want and len(got)==5441 and digest(got)==PRODUCT_MAP
 actual={p.relative_to(dest).as_posix() for p in dest.rglob('*') if p.is_file()};assert actual==set(full)|set(want)
 print(json.dumps({'status':'PASS_EXACT_SOURCE_OVERLAY','head':head,'parent':parent,'tree':parent_tree,'activation_tree':proof['tree'],'base':base,'base_tree':base_tree,'base_count':len(baseline),'base_map':BASE_MAP,'source_only_count':len(pm),'source_only_map':parent_map,'product_count':len(got),'product_map':PRODUCT_MAP,'full_count':len(full),'full_map':digest(full),'qa_additions':len(allowed),'product_remote_paths_changed':0,'overlay_product_files_changed':6,'raw_git_materializer':proof},sort_keys=True))
if __name__=='__main__':main()
