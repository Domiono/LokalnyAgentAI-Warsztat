"""Audit exact native executable ELF class, machine, page alignment and APK equality."""
import struct,hashlib,json,sys,zipfile,re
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
 for name,machine in [('lib/x86_64/libagent_server.so',62),('lib/x86_64/libbob_model_supervisor.so',62),('cross/libbob_model_supervisor-arm64.so',183)]:
  p=base/name;b=p.read_bytes();assert 0<len(b)<=128*1024*1024
  needed=re.findall(r'Shared library: \[(.*?)\]',(base/(p.name+'.elf.txt')).read_text());assert set(needed)<={'libc.so','libm.so','libdl.so','liblog.so','libandroid.so','libz.so'},needed
  items[name]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'needed':needed,**check(b,machine)}
 if sys.argv[1:]==['--apk']:
  with zipfile.ZipFile(base/'probe.apk') as z:
   native={n for n in z.namelist() if n.startswith('lib/')}
   assert native=={n for n in items if n.startswith('lib/')},native
   for n in native:assert z.getinfo(n).compress_type==zipfile.ZIP_STORED and hashlib.sha256(z.read(n)).hexdigest()==items[n]['sha256']
   assert hashlib.sha256(z.read('assets/LICENSE-llama.txt')).hexdigest()=='94f29bbed6a22c35b992c5c6ebf0e7c92f13b836b90f36f461c9cf2f0f1d010d'
 print(json.dumps({'files':items,'apk_equal':sys.argv[1:]==['--apk']},indent=2,sort_keys=True))
