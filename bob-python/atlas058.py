"""Four equal RGBA/RGB PNGs into a 2x2 atlas with repeated edge gutters."""
import re,struct,zlib,os
from png_alpha056 import decode
from program_adapters import safe_path
CAP=8*1024*1024;P=r'([A-Za-z0-9_./-]{1,160}\.png)';DEST=r'([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.png)'
def request(text):
 m=re.fullmatch(r'(?iu)(?:zrób|zrob|utwórz|utworz)\s+atlas(?:\s+tekstur)?\s+'+r'\s+'.join([P]*4)+r'\s+jako\s+'+DEST+r'[?!]?',text.strip());return m.groups() if m else None
def convert(inputs):
 if len(inputs)!=4:raise ValueError('four')
 decoded=[decode(x) for x in inputs];w,h=decoded[0][:2];aw,ah=2*(w+4),2*(h+4)
 if aw*ah>1024*1024 or any(d[:2]!=(w,h) or d[2] not in (3,4) for d in decoded):raise ValueError('equal RGB/RGBA')
 pix=bytearray(aw*ah*4)
 for i,d in enumerate(decoded):
  raw,ch=d[3],d[2];ox=(i%2)*(w+4);oy=(i//2)*(h+4)
  for y in range(h+4):
   sy=min(h-1,max(0,y-2))
   for x in range(w+4):
    sx=min(w-1,max(0,x-2));j=(sy*w+sx)*ch;k=((oy+y)*aw+ox+x)*4
    pix[k:k+4]=raw[j:j+ch] if ch==4 else raw[j:j+ch]+b'\xff'
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+pix[y*aw*4:(y+1)*aw*4] for y in range(ah));out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',aw,ah,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(scan))+chunk(b'IEND',b'')
 a,b,ch,verify,_,_=decode(out)
 if (a,b,ch)!=(aw,ah,4) or verify!=pix:raise ValueError('verification')
 return out,w,h,aw,ah
def report(req,w,h,aw,ah):
 rows=['Zapisano osobny atlas PNG '+req[4]+f': {aw} × {ah}, układ 2×2, margines 2 px powielonych krawędzi.']
 for i,name in enumerate(req[:4]):rows.append(f'{i+1}. {name}: x={(i%2)*(w+4)+2}, y={(i//2)*(h+4)+2}, szer. {w}, wys. {h} px')
 return '\n'.join(rows)+'\nProstokąty od lewego górnego rogu, bez marginesów. Bez skalowania i konwersji profili kolorów; alfa zachowana. Margines ogranicza mieszanie krawędzi, nie gwarantuje wszystkich poziomów mipmap. Oryginały bez zmian.'
def run(ws,req):
 src=[safe_path(ws.root,n,{'.png'}) for n in req[:4]];dest=safe_path(ws.root,req[4],{'.png'},must_exist=False)
 if len(set(src))!=4:raise ValueError('duplicates')
 for i,p in enumerate(dest.parent.iterdir()):
  if i>=2000:raise ValueError('file cap')
  if p.name.casefold()==dest.name.casefold():raise FileExistsError('copy exists')
 images=[]
 for p in src:
  with p.open('rb') as f:images.append(f.read(CAP+1))
 out,w,h,aw,ah=convert(images)
 with dest.open('xb') as f:f.write(out);f.flush();os.fsync(f.fileno())
 if dest.read_bytes()!=out:raise OSError('verification')
 return report(req,w,h,aw,ah)
