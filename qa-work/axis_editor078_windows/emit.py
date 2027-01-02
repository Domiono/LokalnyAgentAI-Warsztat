"""Emit only bounded synthetic evidence; never a raw browser log, key, database or GLB."""
import base64,hashlib,json,sys,stat
from pathlib import Path
p=Path(sys.argv[1]);st=p.lstat();assert p.resolve(strict=True)==p and not p.is_symlink() and stat.S_ISDIR(st.st_mode) and not getattr(st,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024);names=('source-proof.json','system-browser.json','geometry-assets.log','node-distribution.txt','native-proof078.json','native-reaped.json','first-failure078.json','early-failure078.json','status.txt','cleanup.txt')
rows=[]
for n in names:
 f=p/n
 if f.is_file() and not f.is_symlink():
  st=f.lstat();assert stat.S_ISREG(st.st_mode) and not getattr(st,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024) and f.resolve(strict=True)==f; b=f.read_bytes();assert len(b)<=100000;h=hashlib.sha256(b).hexdigest();rows.append({'name':n,'bytes':len(b),'sha256':h,'included':True});print('BOB078_PROOF '+n+' '+h+' '+str(len(b)));print(base64.b64encode(b).decode())
print('BOB078_MANIFEST '+json.dumps(rows,sort_keys=True))
