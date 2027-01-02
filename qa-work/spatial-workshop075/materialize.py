"""One-shot QA-only. Exact immutable released source + exact reviewed text overlay."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path,PurePosixPath
BASE='b98621ed7a4008696f5ab4602bcc1284b9463a6d'
FAILED='55eaedad0a6f89f5a206580d5287042196da258b'
FAILED_TREE='08b1f54eb5457791fbc322ff1d6d654cd7b2bb9b'
OLD_PARENT='e0aa4cc22f181deaf3a22930a8898b01e0a4ef58'
OLD_PARENT_TREE='ebf3b190d4ce0d0bf8caba19c1a0ee3a2903d604'
BASE_MAP='38bbe7b50cf18c5d5a6b5967f2db25563a09006c1541665015a6d23df4ad29b5'
MAP_SHA='87151c674a02ce17d4a4a7bd7c955534d27f09f5854651fc47bdbcfb2669f117'
OVERLAY_MAP='1751458382d74fe0149a583612f68c5da759f6f783995e21769754c3a8b5913b'
PREFIX='qa-work/spatial-workshop075/'
MARKER='qa-work/spatial-workshop075-session-native-probe.txt'
WORKFLOW='.github/workflows/bob-spatial-workshop075-session-native-probe.yml'
BRANCH='refs/heads/bob/spatial-workshop075-session-native-probe'
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def manifest(m):return (json.dumps(m,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode('utf-8')
def pathok(n):
 p=PurePosixPath(n);need(n==p.as_posix() and not p.is_absolute() and all(x not in ('','.','..') and ':' not in x and '\\' not in x and not x.endswith((' ','.')) for x in p.parts),'unsafe path');return p

def checked_map(raw):
 need(sha(raw)==MAP_SHA,'exact copy-map SHA mismatch');m=json.loads(raw);need(m['base']==BASE and m['base_paths']==5418 and m['base_manifest_sha256']==BASE_MAP and len(m['source'])==15,'overlay map identity');return m['source']

def check_base(m):need(len(m)==5418 and sha(manifest(m))==BASE_MAP,'exact released source map mismatch')

def patch_exact(n,old,raw):
 # Byte-preserving exact unified diff apply; no fuzz, shell, external patch tool,
 # implicit filename, offset guessing or CRLF normalization.
 lines=raw.splitlines(keepends=True);orig=old.splitlines(keepends=True)
 need(lines[:2]==[('--- a/'+n+'\n').encode(),('+++ b/'+n+'\n').encode()],'exact patch target');i=2;pos=0;out=[]
 while i<len(lines):
  match=re.fullmatch(rb'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\r\n]*\n',lines[i]);need(match is not None,'hunk header');a,ac,b,bc=[int(x or b'1') for x in match.groups()];start=a-1 if ac else a;newpos=b-1 if bc else b
  need(pos<=start<=len(orig),'hunk position');out.extend(orig[pos:start]);pos=start;need(len(out)==newpos,'new hunk position');i+=1;consumed=added=0
  while i<len(lines) and not lines[i].startswith(b'@@ '):
   x=lines[i];need(x[:1] in (b' ',b'-',b'+'),'unsupported diff line');payload=x[1:];need(payload.endswith(b'\n'),'unterminated patch line')
   if x[:1]!=b'+':need(pos<len(orig) and orig[pos]==payload,'exact hunk context mismatch');pos+=1;consumed+=1
   if x[:1]!=b'-':out.append(payload);added+=1
   i+=1
  need((consumed,added)==(ac,bc),'hunk counts')
 out.extend(orig[pos:]);return b''.join(out)

def apply_overlay(dest,base,rows,read_payload):
 check_base(base);expected=dict(base);seen=set()
 # Validate every payload and compute all changes before writing any file.
 staged=[]
 for x in rows:
  n=x['dest'];path=dest.joinpath(*pathok(n).parts);need(n not in seen,'duplicate destination');seen.add(n)
  if x.get('patch'):
   need(n in base and x['base_sha256']==base[n] and path.is_file() and not path.is_symlink(),'exact patch base');old=path.read_bytes();need(sha(old)==base[n],'exact patch source bytes');p=x['patch'];raw=read_payload(p);need(sha(raw)==x['patch_sha256'],'patch SHA');new=patch_exact(n,old,raw)
  else:
   need(n not in base and x['base_sha256'] is None and not path.exists(),'new path collision');p=x['copy'];new=read_payload(p)
  need(len(new)==x['bytes'] and sha(new)==x['sha256'],'exact overlay result SHA: '+n);staged.append((path,new));expected[n]=x['sha256']
 for p,b in staged:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 actual={}
 for p in dest.rglob('*'):
  need(not p.is_symlink(),'symlink in overlay')
  if p.is_file():actual[p.relative_to(dest).as_posix()]=sha(p.read_bytes())
 need(actual==expected and len(actual)==5428 and sha(manifest(actual))==OVERLAY_MAP,'whole overlay exact file map mismatch')
 return actual

def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.PIPE,timeout=90)
def git_blob(repo,ref):return git(repo,'cat-file','blob',ref)
def git_tree(repo,head):
 m={};fold=set()
 for rec in git(repo,'ls-tree','-r','-z',head).split(b'\0'):
  if not rec:continue
  info,n=rec.split(b'\t',1);mode,kind,oid=info.decode('ascii').split();n=n.decode('utf-8','strict');pathok(n)
  need(mode in ('100644','100755') and kind=='blob' and re.fullmatch('[a-f0-9]{40}',oid) and n.casefold() not in fold,'invalid Git path/blob');fold.add(n.casefold());m[n]=oid
 return m

def extract(repo,head,dest):
 tree=git_tree(repo,head);need(len(tree)==5418,'base path count');dest.mkdir();m={};total=0
 q=subprocess.Popen(['git','-C',str(repo),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
 try:
  for n,oid in sorted(tree.items()):
   q.stdin.write((oid+'\n').encode());q.stdin.flush();h=q.stdout.readline(256);need(h.endswith(b'\n'),'blob header');o,t,z=h.decode('ascii').split();z=int(z);need(o==oid and t=='blob' and 0<=z<=32*1024*1024,'blob identity');total+=z;need(total<=128*1024*1024,'source cap');b=q.stdout.read(z);need(len(b)==z and q.stdout.read(1)==b'\n' and hashlib.sha1(b'blob '+str(z).encode()+b'\0'+b).hexdigest()==oid,'raw Git bytes');p=dest.joinpath(*pathok(n).parts);p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb') as f:f.write(b)
   m[n]=sha(b)
  q.stdin.close();need(q.wait(timeout=30)==0,'blob reader exit')
 finally:
  if q.poll() is None:q.kill();q.wait(timeout=10)
 check_base(m);need(all(sha(dest.joinpath(*pathok(n).parts).read_bytes())==h for n,h in m.items()),'read-back base mismatch');return m

def main(repo,dest,head):
 repo=Path(repo).resolve(strict=True);dest=Path(dest).resolve();need(not dest.exists() and dest.parent.is_dir() and repo not in dest.parents,'isolated empty output required')
 parent,parent_tree=sys.argv[4:6];need(re.fullmatch('[a-f0-9]{40}',parent) and re.fullmatch('[a-f0-9]{40}',parent_tree),'exact bound parent')
 need(os.environ.get('GITHUB_REPOSITORY')=='Domiono/LokalnyAgentAI-Warsztat' and os.environ.get('GITHUB_REF')==BRANCH and os.environ.get('GITHUB_RUN_ATTEMPT')=='1' and os.environ.get('GITHUB_SHA')==head and re.fullmatch('[a-f0-9]{40}',head),'one-shot source scope')
 event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_bytes());need(event.get('before')==parent and event.get('after')==head and event.get('ref')==BRANCH and event.get('created') is False and event.get('forced') is False and event.get('deleted') is False and event.get('repository',{}).get('private') is False,'exact non-created, non-forced public push event')
 need(git(repo,'rev-parse','HEAD').strip().decode()==head and git(repo,'rev-list','--parents','-n1',head).decode().split()==[head,parent] and git(repo,'rev-list','--parents','-n1',parent).decode().split()==[parent,FAILED] and git(repo,'rev-list','--parents','-n1',FAILED).decode().split()==[FAILED,OLD_PARENT] and git(repo,'rev-list','--parents','-n1',OLD_PARENT).decode().split()==[OLD_PARENT,BASE] and git(repo,'rev-parse',FAILED+'^{tree}').decode().strip()==FAILED_TREE and git(repo,'rev-parse',OLD_PARENT+'^{tree}').decode().strip()==OLD_PARENT_TREE and git(repo,'rev-parse',parent+'^{tree}').decode().strip()==parent_tree and git(repo,'rev-parse',BASE+'^{tree}').decode().strip()=='e9c9ab0fe65a625ea7da886ad5f464e144a30879','exact direct parent');before=git(repo,'status','--porcelain','--untracked-files=no')
 rows=checked_map(git_blob(repo,head+':'+PREFIX+'copy-map.json'));payloads={PREFIX+'payload/'+x.get('copy',x.get('patch')) for x in rows};allowed=payloads|{PREFIX+'copy-map.json',PREFIX+'materialize.py'};changed=git(repo,'diff','--name-status','--no-renames',BASE,OLD_PARENT).decode().splitlines();need(len(changed)==len(allowed) and set(changed)=={'A\t'+n for n in allowed},'only exact original QA source additions allowed');changed=git(repo,'diff','--name-status','--no-renames',OLD_PARENT,FAILED).decode().splitlines();need(len(changed)==2 and set(changed)=={'A\tqa-work/spatial-workshop075-native-probe.txt','A\t.github/workflows/bob-spatial-workshop075-native-probe.yml'},'exact original activation additions');changed=git(repo,'diff','--name-status','--no-renames',FAILED,parent).decode().splitlines();need(len(changed)==3 and set(changed)=={'M\t'+PREFIX+n for n in ('copy-map.json','materialize.py','payload/browser_spatial_workshop075.py')},'exact Windows QA session correction paths');changed=git(repo,'diff','--name-status','--no-renames',parent,head).decode().splitlines();need(len(changed)==2 and set(changed)=={'A\t'+MARKER,'A\t'+WORKFLOW},'exact two activation additions')
 m=extract(repo,BASE,dest);out=apply_overlay(dest,m,rows,lambda n:git_blob(repo,head+':'+PREFIX+'payload/'+n))
 need(git(repo,'rev-parse','HEAD').strip().decode()==head and git(repo,'status','--porcelain','--untracked-files=no')==before,'checkout changed')
 print(json.dumps({'status':'PASS_EXACT_DISPOSABLE_OVERLAY','head':head,'base':BASE,'base_tree':git(repo,'rev-parse',BASE+'^{tree}').strip().decode(),'base_paths':len(m),'base_manifest_sha256':BASE_MAP,'overlay_paths':len(out),'overlay_manifest_sha256':sha(manifest(out)),'copy_map_sha256':MAP_SHA,'remote_qa_additions':len(allowed),'checkout_unchanged':True},sort_keys=True),flush=True)
if __name__=='__main__':main(*sys.argv[1:4])
