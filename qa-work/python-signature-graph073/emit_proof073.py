"""Bounded exact text proof and synthetic screenshot hashes. No executable or tokens."""
import argparse,base64,hashlib,json,os,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root;sha=lambda b:hashlib.sha256(b).hexdigest()
allowed=['binding.json','source.json','status-steps.txt','status.txt','windows-root.json','legacy-root.txt','legacy-diagnosis.txt','browser.json','source-recheck.json','cleanup.json']
rows={};budget=384*1024
for n in allowed:
 f=root/n
 if not f.is_file() or f.is_symlink():rows[n]={'status':'missing'};continue
 size=f.stat().st_size
 if size>128*1024 or size>budget:rows[n]={'status':'bounded_hold','bytes':size};continue
 b=f.read_bytes();assert len(b)==size
 try:b.decode('utf-8','strict')
 except UnicodeError:rows[n]={'status':'non_utf8','bytes':size,'sha256':sha(b)};continue
 digest=sha(b);encoded=base64.b64encode(b).decode('ascii');chunks=[encoded[i:i+2500] for i in range(0,len(encoded),2500)] or [''];rows[n]={'status':'emitted','bytes':size,'sha256':digest,'chunks':len(chunks)};budget-=size
 for i,c in enumerate(chunks,1):print(f'BOB073_LOG {n} {digest} {size} {i}/{len(chunks)} {c}')
media={}
if root.is_dir():
 for f in sorted(root.iterdir(),key=lambda x:x.name):
  if len(media)>=12:break
  if f.is_file() and not f.is_symlink() and f.suffix=='.png' and re.fullmatch(r'[A-Za-z0-9._-]{1,120}',f.name) and 0<f.stat().st_size<=5*1024*1024:
   b=f.read_bytes();media[f.name]={'bytes':len(b),'sha256':sha(b)}
proof={'head':os.getenv('GITHUB_SHA'),'parent':os.getenv('EXPECTED_QA_PARENT'),'source':os.getenv('SOURCE_COMMIT'),'tree':os.getenv('SOURCE_TREE'),'files':rows,'ui_artifact_hashes':media};raw=(json.dumps(proof,sort_keys=True,separators=(',',':'))+'\n').encode();print('BOB073_PROOF '+sha(raw)+' '+str(len(raw))+' '+base64.b64encode(raw).decode('ascii'))
