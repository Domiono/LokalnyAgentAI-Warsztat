"""Bounded embedded image dimensions/memory estimate in GLB; no decoding or fetching URI."""
import io,json,struct,re
from program_adapters import safe_path
from png_info052 import header
from jpeg_info056 import inspect_stream
from project_read import scrub

def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:pamięć|pamiec|budżet|budzet)\s+tekstur\s+GLB\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?',text.strip());return m[1] if m else None

def inspect(read,size,metrics=None):
 if not 28<=size<=2**31:raise ValueError('size')
 magic,version,declared=struct.unpack('<4sII',read(0,12));n,kind=struct.unpack('<I4s',read(12,8));off=20+n
 if magic!=b'glTF' or version!=2 or declared!=size or kind!=b'JSON' or n>2_000_000 or n%4 or off+8>size:raise ValueError('header')
 doc=json.loads(read(20,n).decode('utf-8','strict'));length,kind=struct.unpack('<I4s',read(off,8));base=off+8
 if kind!=b'BIN\0' or length%4 or base+length>size or not isinstance(doc,dict):raise ValueError('BIN')
 buf=doc.get('buffers');views=doc.get('bufferViews');images=doc.get('images',[])
 if not all(isinstance(x,list) for x in (buf,views,images)) or not buf or not isinstance(buf[0],dict) or 'uri' in buf[0] or type(buf[0].get('byteLength')) is not int or not 0<=length-buf[0]['byteLength']<=3:raise ValueError('buffer')
 size0=buf[0]['byteLength'];seen=set();rows=[];checked=skipped=duplicates=total=mips=reads=0
 def integer(x):
  if type(x) is not int or x<0:raise ValueError('index')
  return x
 for i,img in enumerate(images[:100]):
  try:
   if not isinstance(img,dict) or 'uri' in img or img.get('extensions'):raise ValueError('external')
   idx=integer(img.get('bufferView'));mime=img.get('mimeType')
   if idx>=len(views) or mime not in ('image/png','image/jpeg'):raise ValueError('format')
   v=views[idx]
   if not isinstance(v,dict) or v.get('buffer')!=0 or v.get('extensions'):raise ValueError('view')
   vo=integer(v.get('byteOffset',0));vl=integer(v.get('byteLength'))
   if not vl or vo+vl>size0:raise ValueError('range')
   key=(vo,vl,mime)
   if key in seen:duplicates+=1;continue
   if mime=='image/png':
    if vl<33:raise ValueError('short')
    w,h,*_=header(read(base+vo,33))
   else:
    cap=min(vl,1024*1024)
    if reads+cap>4*1024*1024:raise ValueError('read budget')
    reads+=cap;w,h,*_=inspect_stream(io.BytesIO(read(base+vo,cap)))
   seen.add(key);checked+=1;mem=w*h*4;total+=mem
   chain=0;ww,hh=w,h
   while True:
    chain+=ww*hh*4
    if ww==hh==1:break
    ww=max(1,ww//2);hh=max(1,hh//2)
   mips+=chain
   name=img.get('name');name=scrub(re.sub(r'[\x00-\x1f]',' ',name))[:80] if isinstance(name,str) and name else f'Obraz {i+1}'
   rows.append((mem,f'{i+1}. {name}: {w} × {h}, RGBA8 {mem} B'))
  except (ValueError,TypeError,IndexError,struct.error,OSError):skipped+=1
 skipped+=max(0,len(images)-100)
 if metrics is not None:metrics.update(images=len(images),checked=checked,duplicates=duplicates,skipped=skipped,total=total,mips=mips)
 rows.sort(key=lambda r:(-r[0],r[1]))
 return '\n'.join([f'GLB: obrazy {len(images)}, potwierdzone unikalne nagłówki {checked}, powielone zakresy {duplicates}, pominięte {skipped}.',f'RGBA8: razem {total} B; z pełnymi mipmapami {mips} B.',*[s for _,s in rows[:10]],'Szacunek pamięci nieskompresowanych obrazów na podstawie osadzonych nagłówków PNG/JPEG, nie rzeczywista pamięć GPU; nie pobieram URI, nie dekoduję obrazów ani nie zmieniam modelu.'])
def run(w,path,metrics=None):
 p=safe_path(w.root,path,{'.glb'})
 with p.open('rb') as f:
  f.seek(0,2);size=f.tell()
  def read(off,n):
   f.seek(off);data=f.read(n)
   if len(data)!=n:raise ValueError('read')
   return data
  return inspect(read,size,metrics)
