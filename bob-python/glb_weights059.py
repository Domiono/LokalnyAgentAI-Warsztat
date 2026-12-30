"""Audit embedded single-set GLB skin weight vectors, not rig motion or deformation."""
import json,re,struct,math
from program_adapters import safe_path
from glb_bounds059 import integer
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+wagi\s+(?:szkieletu|skinningu)\s+GLB\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?',text.strip())
 return m[1] if m else None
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
 rows=[];cache={};samples=used=good=bad=held=unskinned=0
 def weights(index,vertices):
  nonlocal samples,used
  i=integer(index);key=(i,vertices)
  if key in cache:return cache[key]
  a=acc[i]
  if not isinstance(a,dict) or a.get('type')!='VEC4' or 'sparse' in a or a.get('extensions'):raise ValueError('unsupported')
  typ=a.get('componentType');norm=a.get('normalized',False)
  if typ==5126 and norm is False:step,fmt,div=4,'f',1
  elif typ==5121 and norm is True:step,fmt,div=1,'B',255
  elif typ==5123 and norm is True:step,fmt,div=2,'H',65535
  else:raise ValueError('component')
  count=integer(a.get('count'));v=views[integer(a.get('bufferView'))];ao=integer(a.get('byteOffset',0));vo=integer(v.get('byteOffset',0));vl=integer(v.get('byteLength'));stride=integer(v.get('byteStride',4*step))
  if not 1<=count<=200000 or count!=vertices or samples+count>200000 or integer(v.get('buffer'))!=0 or v.get('extensions') or ao%step or vo%step or not 4*step<=stride<=252 or stride%4 or vo+vl>bs:raise ValueError('view')
  span=(count-1)*stride+4*step
  if ao+span>vl or used+span>8000000:raise ValueError('limit')
  samples+=count;used+=span;data=read(base+vo+ao,span);invalid=offsum=zero=0
  for k in range(count):
   w=tuple(x/div for x in struct.unpack_from('<4'+fmt,data,k*stride))
   if any(not math.isfinite(x) or x<0 or x>1 for x in w):invalid+=1;continue
   total=sum(w)
   if total<=1e-8:zero+=1
   if not .98<=total<=1.02:offsum+=1
  result=(count,invalid,offsum,zero);cache[key]=result;return result
 for mi,m in enumerate(meshes):
  p=m.get('primitives') if isinstance(m,dict) else None
  if not isinstance(p,list) or len(p)>512:raise ValueError('primitives')
  for pi,item in enumerate(p):
   if len(rows)>=20:held+=1;continue
   name=f'Siatka {mi+1}, prymityw {pi+1}'
   try:
    if not isinstance(item,dict) or item.get('extensions') or not isinstance(item.get('attributes'),dict):raise ValueError('primitive')
    a=item['attributes']
    if not any(k.startswith(('WEIGHTS_','JOINTS_')) for k in a):unskinned+=1;continue
    if set(k for k in a if k.startswith(('WEIGHTS_','JOINTS_')))!={'WEIGHTS_0','JOINTS_0'}:raise ValueError('multi')
    pos=acc[integer(a.get('POSITION'))];j=acc[integer(a.get('JOINTS_0'))]
    count=integer(pos.get('count'))
    if pos.get('type')!='VEC3' or j.get('type')!='VEC4' or j.get('count')!=count:raise ValueError('count')
    n,invalid,offsum,zero=weights(a['WEIGHTS_0'],count)
    if invalid or offsum:bad+=1
    else:good+=1
    rows.append(name+f': wierzchołki {n}, wartości niepoprawne {invalid}, suma poza 0.98–1.02: {offsum}, zerowe wagi {zero}.')
   except (ValueError,TypeError,IndexError,KeyError,struct.error,OverflowError,AttributeError):held+=1;rows.append(name+': niepotwierdzone wagi.')
 return '\n'.join([f'GLB: wagi w tolerancji {good}, z odchyleniami {bad}, niepotwierdzone {held}, bez wag {unskinned}. Odczytane wektory {samples}.',*rows,'Kontrola jednego zestawu WEIGHTS_0 w BIN, tolerancja pomocnicza 0.98–1.02; nie weryfikuję indeksów JOINTS, anatomii, wiązania ani animacji. Bez zmian pliku.'])
def run(w,path):
 p=safe_path(w.root,path,{'.glb'})
 with p.open('rb') as f:
  f.seek(0,2);size=f.tell()
  def read(off,n):
   f.seek(off);data=f.read(n)
   if len(data)!=n:raise ValueError('read')
   return data
  return inspect(read,size)
