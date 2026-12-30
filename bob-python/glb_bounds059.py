"""Measure local mesh-position bounds from explicit embedded FLOAT VEC3 bytes."""
import json,struct,math,re
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:wymiary|granice|rozmiar)\s+siatek\s+GLB\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?',text.strip())
 return m[1] if m else None
def integer(x):
 if type(x)!=int or not 0<=x<=2**31:raise ValueError('integer')
 return x
def inspect(read,size):
 if not 28<=size<=2**31:raise ValueError('size')
 magic,version,declared=struct.unpack('<4sII',read(0,12));n,kind=struct.unpack('<I4s',read(12,8));off=20+n
 if magic!=b'glTF' or version!=2 or declared!=size or kind!=b'JSON' or n>2000000 or n%4 or off+8>size:raise ValueError('header')
 doc=json.loads(read(20,n).decode('utf-8','strict'));length,kind=struct.unpack('<I4s',read(off,8));base=off+8
 if kind!=b'BIN\0' or length%4 or base+length>size or not isinstance(doc,dict):raise ValueError('BIN')
 buf,views,acc,meshes=[doc.get(k) for k in ('buffers','bufferViews','accessors','meshes')]
 if not all(isinstance(x,list) for x in (buf,views,acc,meshes)) or not buf or not isinstance(buf[0],dict) or 'uri' in buf[0]:raise ValueError('buffer')
 bs=integer(buf[0].get('byteLength'))
 if not 0<=length-bs<=3 or len(meshes)>512:raise ValueError('buffer or mesh count')
 rows=[];cache={};samples=used=checked=held=declared_mismatch=0
 def bounds(index):
  nonlocal samples,used
  i=integer(index)
  if i in cache:return cache[i]
  a=acc[i]
  if not isinstance(a,dict) or a.get('type')!='VEC3' or a.get('componentType')!=5126 or a.get('normalized',False) or 'sparse' in a or a.get('extensions'):raise ValueError('unsupported')
  count=integer(a.get('count'));v=views[integer(a.get('bufferView'))];offset=integer(a.get('byteOffset',0));vo=integer(v.get('byteOffset',0));vl=integer(v.get('byteLength'));stride=integer(v.get('byteStride',12))
  if not 1<=count<=200000 or count+samples>200000 or integer(v.get('buffer'))!=0 or v.get('extensions') or offset%4 or vo%4 or not 12<=stride<=252 or stride%4 or vo+vl>bs:raise ValueError('held')
  span=(count-1)*stride+12
  if offset+span>vl or used+span>8000000:raise ValueError('limit')
  samples+=count;used+=span;data=read(base+vo+offset,span);lo=[math.inf]*3;hi=[-math.inf]*3
  for k in range(count):
   point=struct.unpack_from('<3f',data,k*stride)
   if not all(math.isfinite(x) for x in point):raise ValueError('nonfinite')
   for j,x in enumerate(point):lo[j]=min(lo[j],x);hi[j]=max(hi[j],x)
  dmin=a.get('min');dmax=a.get('max')
  def declared_ok(d,actual):
   return isinstance(d,list) and len(d)==3 and all(type(x) in (float,int) and math.isfinite(x) and math.isclose(x,z,rel_tol=1e-5,abs_tol=1e-6) for x,z in zip(d,actual))
  mismatch=not (declared_ok(dmin,lo) and declared_ok(dmax,hi))
  result=(lo,hi,mismatch);cache[i]=result;return result
 for mi,m in enumerate(meshes):
  p=m.get('primitives') if isinstance(m,dict) else None
  if not isinstance(p,list) or len(p)>512:raise ValueError('primitives')
  for pi,item in enumerate(p):
   if len(rows)>=20:held+=1;continue
   name=f'Siatka {mi+1}, prymityw {pi+1}'
   try:
    if not isinstance(item,dict) or item.get('extensions') or not isinstance(item.get('attributes'),dict):raise ValueError('primitive')
    lo,hi,bad=bounds(item['attributes'].get('POSITION'));size3=[h-l for l,h in zip(lo,hi)]
    checked+=1;declared_mismatch+=int(bad)
    rows.append(name+': lokalne XYZ '+ ' × '.join(f'{x:.3f}' for x in size3)+(' (min/max deklarowane różnią się lub brak)' if bad else '')+'.')
   except (ValueError,TypeError,IndexError,KeyError,struct.error,OverflowError,AttributeError):held+=1;rows.append(name+': niepotwierdzone wymiary.')
 return '\n'.join([f'GLB: potwierdzone wymiary prymitywów {checked}, niepotwierdzone {held}, rozbieżne lub brak deklaracji min/max {declared_mismatch}. Odczytane pozycje {samples}.',*rows,'Wymiary w lokalnych współrzędnych siatki, nie wymiar całej sceny ani postaci po animacji. Nie uwzględniam transformacji, skinningu, morphów ani skali świata. Bez zmian pliku.'])
def run(w,path):
 p=safe_path(w.root,path,{'.glb'})
 with p.open('rb') as f:
  f.seek(0,2);size=f.tell()
  def read(off,n):
   f.seek(off);data=f.read(n)
   if len(data)!=n:raise ValueError('read')
   return data
  return inspect(read,size)
