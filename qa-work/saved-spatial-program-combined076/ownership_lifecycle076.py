"""Scratch exclusively owned by this exact first-attempt public QA job."""
import os,sys,stat,json,re,shutil
from pathlib import Path
mode=sys.argv[1];assert mode in ('create','check','cleanup')
def safe(p,directory=None):
 s=p.lstat();assert not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&0x400,'unexpected link/reparse point'
 if directory is not None:assert stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode)
 return s
def exists(p):
 try:p.lstat();return True
 except FileNotFoundError:return False
root=Path(os.environ['RUNNER_TEMP']).absolute();assert root.resolve(strict=True)==root;safe(root,True);scratch=root/'saved-spatial-program-combined076';marker=scratch/'.saved-spatial-program-combined076-owned.json';run=os.environ['GITHUB_RUN_ID'];head=os.environ['GITHUB_SHA'];job=os.environ['GITHUB_JOB'];assert re.fullmatch('[0-9]+',run) and re.fullmatch('[0-9a-f]{40}',head) and job=='geometry-windows' and os.environ['GITHUB_RUN_ATTEMPT']=='1'
def identity():
 s=safe(scratch,True);return {'schema':'saved-spatial-program-combined076-owned.1','root':str(root),'scratch':str(scratch),'head':head,'run':run,'job':job,'dev':s.st_dev,'ino':s.st_ino}
if mode=='create':
 assert not exists(scratch),'preexisting scratch HOLD untouched';scratch.mkdir();owner=identity()
 with marker.open('xb') as f:f.write(json.dumps(owner,sort_keys=True).encode())
 safe(marker,False);print('PASS exclusive exact owned scratch')
else:
 if not exists(scratch):assert mode=='cleanup';print('SKIP no scratch created');sys.exit(0)
 owner=identity();safe(marker,False);assert marker.stat().st_size<=2048 and json.loads(marker.read_bytes())==owner,'owner mismatch HOLD untouched'
 if mode=='cleanup':
  runtime=scratch/'qa-runtime';started=runtime/'native-started.json'
  if exists(started):
   safe(started,False);assert json.loads(started.read_bytes())=={'owned':True,'schema':'saved-spatial-program-combined076-native-started'};reaped=runtime/'native-reaped.json';safe(reaped,False);assert reaped.stat().st_size<=4096;q=json.loads(reaped.read_bytes());assert q['browser_closed'] is True and q['all_reaped'] is True and all(x['reaped'] is True and type(x['pid'])==int for x in q['children']),'native reaping unavailable HOLD untouched'
  stack=[scratch];seen=0
  while stack:
   d=stack.pop();safe(d,True)
   with os.scandir(d) as entries:
    for e in entries:
     seen+=1;assert seen<=200000;p=Path(e.path);s=safe(p)
     if stat.S_ISDIR(s.st_mode):stack.append(p)
     else:assert stat.S_ISREG(s.st_mode)
  assert identity()==owner and json.loads(marker.read_bytes())==owner
  shutil.rmtree(scratch);assert not exists(scratch);print('PASS exact owned scratch removed',seen)
 else:print('PASS exact owned scratch marker')
