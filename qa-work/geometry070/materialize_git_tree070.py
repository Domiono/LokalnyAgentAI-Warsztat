"""QA-only exact source snapshot from Git objects, never edit checkout/config."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path,PurePosixPath
MAX_TOTAL=128*1024*1024
MAX_FILE=32*1024*1024
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def git(repo,*args):
 return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.PIPE,timeout=90)
def digest(b):
 return hashlib.sha1(b'blob '+str(len(b)).encode('ascii')+b'\0'+b).hexdigest()
def materialize(repo,dest,head):
 repo=Path(repo).resolve(strict=True);dest=Path(dest).resolve();need(re.fullmatch('[a-f0-9]{40}',head) is not None,'head format')
 need(not dest.exists() and dest.parent.is_dir() and repo not in dest.parents,'fresh isolated destination')
 before=git(repo,'status','--porcelain','--untracked-files=no')
 need(git(repo,'rev-parse','HEAD').strip().decode()==head,'exact checkout head')
 # Original worktree may contain Git-for-Windows conversion differences.
 # Never consume worktree files; preserve precise observed tracked status.
 tree=git(repo,'rev-parse','HEAD^{tree}').strip().decode();raw=git(repo,'ls-tree','-r','-z',head);expected={};casefold=set();dirs=set()
 for rec in raw.split(b'\0'):
  if not rec:continue
  info,rawname=rec.split(b'\t',1);mode,kind,oid=info.decode('ascii').split();name=rawname.decode('utf-8','strict')
  p=PurePosixPath(name);need(kind=='blob' and mode in ('100644','100755') and re.fullmatch('[a-f0-9]{40}',oid) is not None,'regular tracked blob required')
  need(name==p.as_posix() and not p.is_absolute() and all(x not in ('','.','..') and ':' not in x and '\\' not in x and not x.endswith((' ','.')) for x in p.parts),'safe tracked path')
  need(name.casefold() not in casefold and name not in expected,'duplicate case insensitive path')
  casefold.add(name.casefold());expected[name]=oid;dirs.update(x.as_posix()+'/' for x in p.parents if x.as_posix()!='.')
 need(1<=len(expected)<=20000,'tracked count')
 hashes={};total=0;dest.mkdir()
 # git archive itself can honor checkout conversion attributes; use raw
 # cat-file --batch without --filters/--textconv. Every response is checked
 # against the exact object id from ls-tree before the file is materialized.
 q=subprocess.Popen(['git','-C',str(repo),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
 try:
  for n,oid in sorted(expected.items()):
   q.stdin.write((oid+'\n').encode('ascii'));q.stdin.flush()
   header=q.stdout.readline(256);need(header.endswith(b'\n'),'blob response header')
   got,kind,size=header.strip().decode('ascii').split();size=int(size)
   need(got==oid and kind=='blob' and 0<=size<=MAX_FILE,'exact bounded blob response')
   total+=size;need(total<=MAX_TOTAL,'source total cap')
   data=q.stdout.read(size);terminator=q.stdout.read(1)
   need(len(data)==size and terminator==b'\n' and digest(data)==oid,'raw Git blob mismatch: '+n)
   path=dest.joinpath(*PurePosixPath(n).parts);path.parent.mkdir(parents=True,exist_ok=True)
   with path.open('xb') as f:f.write(data)
   hashes[n]=hashlib.sha256(data).hexdigest()
  q.stdin.close();need(q.wait(timeout=30)==0,'cat-file process failed')
 finally:
  if q.poll() is None:q.kill();q.wait(timeout=10)
 need(git(repo,'rev-parse','HEAD').strip().decode()==head and git(repo,'status','--porcelain','--untracked-files=no')==before,'checkout changed')
 # Read actual files again, not just archive data, ensuring exact byte materialization.
 need(all(hashlib.sha256(dest.joinpath(*PurePosixPath(n).parts).read_bytes()).hexdigest()==h for n,h in hashes.items()),'destination blob mismatch')
 canonical=json.dumps(hashes,sort_keys=True,indent=2,ensure_ascii=False)+'\n'
 print(json.dumps({'status':'PASS_EXACT_GIT_BLOBS','head':head,'tree':tree,'tracked_files':len(hashes),'tracked_bytes':total,'sha256_manifest':hashlib.sha256(canonical.encode()).hexdigest(),'checkout_unchanged':True,'checkout_status_sha256':hashlib.sha256(before).hexdigest(),'checkout_status_bytes':len(before)},sort_keys=True),flush=True)
 return hashes
if __name__=='__main__':materialize(*sys.argv[1:])
