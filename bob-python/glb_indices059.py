"""Bounded local TRIANGLES index range audit on embedded GLB BIN bytes."""
import json,re,struct
from program_adapters import safe_path
from glb_bounds059 import integer
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+indeksy\s+siatek\s+GLB\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?',text.strip())
 return m[1] if m else None
def inspect(read,size,metrics=None):
 if not 28<=size<=2**31:raise ValueError('size')
 magic,version,declared=struct.unpack('<4sII',read(0,12));n,kind=struct.unpack('<I4s',read(12,8));off=20+n
 if magic!=b'glTF' or version!=2 or declared!=size or kind!=b'JSON' or n>2000000 or n%4 or off+8>size:raise ValueError('header')
 doc=json.loads(read(20,n).decode('utf-8','strict'));length,kind=struct.unpack('<I4s',read(off,8));base=off+8
 if kind!=b'BIN\0' or length%4 or base+length>size or not isinstance(doc,dict):raise ValueError('BIN')
 buf,views,acc,meshes=[doc.get(k) for k in ('buffers','bufferViews','accessors','meshes')]
 if not all(isinstance(x,list) for x in (buf,views,acc,meshes)) or not buf or not isinstance(buf[0],dict) or 'uri' in buf[0]:raise ValueError('buffer')
 bs=integer(buf[0].get('byteLength'))
 if not 0<=length-bs<=3 or len(meshes)>512:raise ValueError('buffer or mesh count')
 rows=[];checked=invalid=held=samples=0;cache={}
 def indices(i,vertices):
  nonlocal samples
  key=(i,vertices)
  if key in cache:return cache[key]
  a=acc[integer(i)]
  if not isinstance(a,dict) or a.get('type')!='SCALAR' or a.get('componentType') not in (5121,5123,5125) or a.get('normalized',False) or 'sparse' in a or a.get('extensions'):raise ValueError('unsupported')
  step,fmt={5121:(1,'B'),5123:(2,'H'),5125:(4,'I')}[a['componentType']]
  count=integer(a.get('count'));v=views[integer(a.get('bufferView'))];ao=integer(a.get('byteOffset',0));vo=integer(v.get('byteOffset',0));vl=integer(v.get('byteLength'))
  if not 1<=count<=300000 or count+samples>300000 or integer(v.get('buffer'))!=0 or v.get('extensions') or 'byteStride' in v or ao%step or vo%step or vo+vl>bs or ao+count*step>vl:raise ValueError('held')
  samples+=count;bad=0;maximum=0
  for (x,) in struct.iter_unpack('<'+fmt,read(base+vo+ao,count*step)):
   maximum=max(maximum,x);bad+=x>=vertices
  out=(count,maximum,bad);cache[key]=out;return out
 for mi,m in enumerate(meshes):
  p=m.get('primitives') if isinstance(m,dict) else None
  if not isinstance(p,list) or len(p)>512:raise ValueError('primitives')
  for pi,item in enumerate(p):
   if len(rows)>=20:held+=1;continue
   name=f'Siatka {mi+1}, prymityw {pi+1}'
   try:
    if not isinstance(item,dict) or item.get('extensions') or item.get('mode',4)!=4 or not isinstance(item.get('attributes'),dict) or 'indices' not in item:raise ValueError('primitive')
    a=acc[integer(item['attributes'].get('POSITION'))]
    if not isinstance(a,dict) or a.get('type')!='VEC3':raise ValueError('position')
    verts=integer(a.get('count'))
    if verts<1:raise ValueError('position')
    count,maximum,bad=indices(integer(item['indices']),verts)
    if bad or count%3:invalid+=1
    else:checked+=1
    rows.append(name+f': indeksy {count}, największy {maximum}, deklarowane pozycje {verts}, poza zakresem {bad}'+(', liczba indeksów niepodzielna przez 3' if count%3 else '')+'.')
   except (ValueError,TypeError,IndexError,KeyError,struct.error,OverflowError,AttributeError):held+=1;rows.append(name+': niepotwierdzone indeksy.')
 if metrics is not None:metrics.update(checked=checked,invalid=invalid,held=held,samples=samples)
 return '\n'.join([f'GLB: indeksowane prymitywy TRIANGLES poprawne zakresowo {checked}, błędne {invalid}, niepotwierdzone {held}. Odczytane indeksy {samples}.',*rows,'Porównuję rzeczywiste indeksy BIN z deklarowaną liczbą POSITION; nie weryfikuję geometrii pozycji, topologii, modyfikatorów ani działania modelu. Bez zmian pliku.'])
def run(w,path):
 p=safe_path(w.root,path,{'.glb'})
 with p.open('rb') as f:
  f.seek(0,2);size=f.tell()
  def read(off,n):
   f.seek(off);data=f.read(n)
   if len(data)!=n:raise ValueError('read')
   return data
  return inspect(read,size)
