"""Audit exact native executable ELF class, machine, page alignment and APK equality."""
import struct,hashlib,json,sys,zipfile
from pathlib import Path
def check(data,machine,interp_expected="/system/bin/linker64"):
 assert data[:7]==b'\x7fELF\x02\x01\x01'
 e=struct.unpack_from('<16sHHIQQQIHHHHHH',data)
 assert e[1]==3 and e[2]==machine and e[4]>0 and e[9]>=56 and e[10]>0
 phoff,phsize,phnum=e[5],e[9],e[10]
 assert phoff+phsize*phnum<=len(data)
 load=[];interp=[]
 for i in range(phnum):
  t,flags,off,va,pa,fs,ms,align=struct.unpack_from('<IIQQQQQQ',data,phoff+i*phsize)
  assert off+fs<=len(data)
  if t==1:
   assert align>=16384 and align&(align-1)==0 and off%16384==va%16384 and fs<=ms
   assert not (flags&2 and flags&1),'W+X load'
   load.append({'alignment':align,'offset':off,'vaddr':va,'flags':flags})
  if t==3:interp.append(data[off:off+fs].rstrip(b'\0').decode())
 assert load and interp==[interp_expected],interp
 return {'machine':machine,'entry':e[4],'loads':load,'interp':interp[0]}
if __name__=='__main__':
 base=Path('build');items={}
 for abi,machine in [('arm64-v8a',183),('x86_64',62)]:
  for name in ['libbob_owned_supervisor.so','libbob_qa_worker.so']:
   p=base/'lib'/abi/name;b=p.read_bytes();assert 0<len(b)<=1024*1024
   items[p.relative_to(base).as_posix()]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),**check(b,machine)}
 if sys.argv[1:]==['--apk']:
  with zipfile.ZipFile(base/'probe.apk') as z:
   native={n for n in z.namelist() if n.startswith('lib/')}
   assert native==set(items),native
   for n,m in items.items():
    assert z.getinfo(n).compress_type==zipfile.ZIP_STORED and hashlib.sha256(z.read(n)).hexdigest()==m['sha256']
 print(json.dumps({'files':items,'apk_equal':sys.argv[1:]==['--apk']},indent=2,sort_keys=True))
