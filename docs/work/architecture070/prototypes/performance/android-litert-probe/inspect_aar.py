"""Static exact archive/ELF inventory; does not execute vendor code."""
from pathlib import Path
import zipfile,hashlib,io,json,re,subprocess,struct
P=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def class_members(b):
 assert b[:4]==b'\xca\xfe\xba\xbe'
 c=struct.unpack_from('>H',b,8)[0];q=10;cp=[None]*c;i=1
 while i<c:
  tag=b[q];q+=1
  if tag==1:
   n=struct.unpack_from('>H',b,q)[0];q+=2;cp[i]=b[q:q+n].decode('utf-8','replace');q+=n
  elif tag in (3,4,9,10,11,12,17,18):q+=4
  elif tag in (5,6):q+=8;i+=1
  elif tag in (7,8,16,19,20):q+=2
  elif tag==15:q+=3
  else:raise ValueError(tag)
  i+=1
 q+=6;n=struct.unpack_from('>H',b,q)[0];q+=2+2*n
 def members(q):
  n=struct.unpack_from('>H',b,q)[0];q+=2;out=[]
  for _ in range(n):
   flags,name,desc,attrs=struct.unpack_from('>HHHH',b,q);q+=8
   out.append([flags,cp[name],cp[desc]])
   for __ in range(attrs):
    length=struct.unpack_from('>I',b,q+2)[0];q+=6+length
  return out,q
 f,q=members(q);m,q=members(q)
 return {'class_major':struct.unpack_from('>H',b,6)[0],'fields':f,'methods':m}
def inspect():
 out={}
 for p in sorted((P/'packages').glob('*.aar')):
  b=p.read_bytes()
  x={'bytes':len(b),'sha256':sha(b),'entries':[],'elf':{},'classes':{}}
  with zipfile.ZipFile(io.BytesIO(b)) as z:
   assert z.testzip() is None
   for n in z.namelist():
    if n.endswith('/'):continue
    data=z.read(n);x['entries'].append({'path':n,'bytes':len(data),'sha256':sha(data)})
    if n=='AndroidManifest.xml':x['manifest']=data.decode()
    if n.startswith('jni/') and n.endswith('.so'):
     dest=P/'packages'/'elf'/p.stem/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
     r=subprocess.check_output(['readelf','-h','-d',str(dest)],text=True)
     x['elf'][n]={'machine':next(v.strip() for v in r.splitlines() if 'Machine:' in v),'needed':re.findall(r'Shared library: \[([^\]]+)\]',r),'soname':re.findall(r'Library soname: \[([^\]]+)\]',r)}
    if n=='classes.jar' and p.name.startswith('litertlm-'):
     with zipfile.ZipFile(io.BytesIO(data)) as jar:
      for cl in ('Engine','Engine$Companion','LogSeverity','EngineConfig','LiteRtLmJni','Backend$CPU','ModelInfo'):
       path='com/google/ai/edge/litertlm/'+cl+'.class'
       if path in jar.namelist():x['classes'][cl]=class_members(jar.read(path))
  out[p.name]=x
 (P/'metadata'/'archive-inspection.json').write_text(json.dumps(out,indent=2))
 for k,v in out.items():print(k,v['bytes'],v['sha256'],list(v['elf']))
if __name__=='__main__':inspect()
