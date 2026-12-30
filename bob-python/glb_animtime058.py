"""Read explicit GLB animation time samples from embedded BIN, never loads meshes."""
import json,struct,math,re
from program_adapters import safe_path
from project_read import scrub
MAX_JSON=2_000_000;MAX_SAMPLES=200000

def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:czasy|długości|dlugosci)\s+animacji\s+GLB\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?',text.strip());return m[1] if m else None

def inspect(read,size):
 if not 28<=size<=2**31:raise ValueError('size')
 magic,version,declared=struct.unpack('<4sII',read(0,12));n,kind=struct.unpack('<I4s',read(12,8));off=20+n
 if magic!=b'glTF' or version!=2 or declared!=size or kind!=b'JSON' or n>MAX_JSON or n%4 or off+8>size:raise ValueError('header')
 doc=json.loads(read(20,n).decode('utf-8','strict'));length,kind=struct.unpack('<I4s',read(off,8));base=off+8
 if kind!=b'BIN\0' or length%4 or base+length>size or not isinstance(doc,dict):raise ValueError('BIN')
 buf=doc.get('buffers');views=doc.get('bufferViews');acc=doc.get('accessors');anims=doc.get('animations',[])
 if not all(isinstance(x,list) for x in (buf,views,acc,anims)) or not buf or not isinstance(buf[0],dict) or 'uri' in buf[0] or type(buf[0].get('byteLength')) is not int or not 0<=length-buf[0]['byteLength']<=3:raise ValueError('buffer')
 buf_size=buf[0]['byteLength'];cache={};samples=0;rows=[];checked=invalid=held=0
 def integer(x):
  if type(x) is not int or x<0:raise ValueError('index')
  return x
 def timing(index):
  nonlocal samples
  index=integer(index)
  if index in cache:return cache[index]
  if index>=len(acc) or not isinstance(acc[index],dict):raise ValueError('accessor')
  a=acc[index]
  if a.get('type')!='SCALAR' or a.get('componentType')!=5126 or a.get('normalized',False) or 'sparse' in a or a.get('extensions'):raise ValueError('unsupported')
  count=integer(a.get('count'));idx=integer(a.get('bufferView'));ao=integer(a.get('byteOffset',0))
  if not 1<=count<=100000 or samples+count>MAX_SAMPLES or idx>=len(views) or not isinstance(views[idx],dict):raise ValueError('limit')
  v=views[idx];vo=integer(v.get('byteOffset',0));vl=integer(v.get('byteLength'));stride=integer(v.get('byteStride',4))
  if v.get('buffer')!=0 or v.get('extensions') or stride!=4 or ao%4 or vo%4 or vo+vl>buf_size or ao+count*4>vl:raise ValueError('view')
  samples+=count;values=struct.iter_unpack('<f',read(base+vo+ao,count*4));first=last=None;bad=False
  for (x,) in values:
   if not math.isfinite(x) or x<0 or last is not None and x<=last:bad=True
   if first is None:first=x
   last=x
  result=None if bad else (first,last);cache[index]=result;return result
 for i,clip in enumerate(anims[:20]):
  if not isinstance(clip,dict):held+=1;continue
  name=clip.get('name');name=scrub(re.sub(r'[\r\n\x00-\x1f]',' ',name))[:80] if isinstance(name,str) and name else f'Animacja {i+1}'
  samplers=clip.get('samplers');bad=False;missing=False;times=[]
  if not isinstance(samplers,list) or not 1<=len(samplers)<=64:held+=1;rows.append(f'{i+1}. {name}: niepotwierdzone czasy.');continue
  for s in samplers:
   try:
    t=timing(s.get('input') if isinstance(s,dict) else None)
    if t is None:bad=True
    else:times.append(t)
   except (ValueError,TypeError,IndexError,struct.error):missing=True
  if bad:invalid+=1;rows.append(f'{i+1}. {name}: nieprawidłowe czasy (ujemne, NaN lub nieskończone lub nierosnące).')
  elif missing:held+=1;rows.append(f'{i+1}. {name}: niepotwierdzone czasy (nieobsługiwane lub brak danych).')
  else:
   start=min(t[0] for t in times);end=max(t[1] for t in times);checked+=1;rows.append(f'{i+1}. {name}: początek {start:.3f} s, koniec {end:.3f} s, zakres {end-start:.3f} s.')
 held+=max(0,len(anims)-20)
 return '\n'.join([f'GLB: animacje {len(anims)}, potwierdzone czasy {checked}, nieprawidłowe {invalid}, niepotwierdzone {held}. Próbki wejścia: {samples}.',*rows,'Odczyt rzeczywistych czasów samplerów FLOAT SCALAR z osadzonego BIN; nie oceniam ruchu, interpolacji, kanałów wyjściowych ani poprawności całej animacji. Bez uruchamiania i zmian.'])
def run(w,path):
 p=safe_path(w.root,path,{'.glb'})
 with p.open('rb') as f:
  f.seek(0,2);size=f.tell()
  def read(off,n):
   f.seek(off);data=f.read(n)
   if len(data)!=n:raise ValueError('read')
   return data
  return inspect(read,size)
