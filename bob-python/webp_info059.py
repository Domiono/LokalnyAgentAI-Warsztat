"""Bounded read-only WebP RIFF canvas and feature metadata, not pixel decoding."""
import re,struct
from program_adapters import safe_path
LIMIT=8*1024*1024
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:metadane|wymiary|rozmiar)\s+WebP\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.webp)[?!]?',text.strip())
 return m[1] if m else None
def inspect_stream(f):
 def take(n):
  # Small fixed headers may arrive in pieces from a provider.
  data=bytearray()
  while len(data)<n:
   part=f.read(n-len(data))
   if not part:raise ValueError('truncated')
   data.extend(part)
  return data
 def discard(n):
  # Consume actual bytes, never rely on seek/declared file size.
  while n:
   part=f.read(min(n,65536))
   if not part:raise ValueError('truncated')
   n-=len(part)
 head=take(12);size=struct.unpack_from('<I',head,4)[0]+8
 if not 20<=size<=LIMIT or head[:4]!=b'RIFF' or head[8:12]!=b'WEBP':raise ValueError('RIFF')
 pos=12;canvas=None;alpha=False;animated=False;image=None;frames=0;anim=0;chunks=0
 while pos<size:
  if pos+8>size or chunks>=256:raise ValueError('chunk')
  tag,n=struct.unpack('<4sI',take(8));pos+=8+n+(n&1);chunks+=1
  if pos>size:raise ValueError('length')
  used=0
  if tag==b'VP8X':
   if chunks!=1 or n!=10:raise ValueError('VP8X')
   v=take(10);used=10
   if v[0]&0xc1 or any(v[1:4]):raise ValueError('VP8X')
   flag=v[0];alpha=bool(flag&16);animated=bool(flag&2);canvas=(int.from_bytes(v[4:7],'little')+1,int.from_bytes(v[7:10],'little')+1)
  elif tag in (b'VP8 ',b'VP8L'):
   if image or animated:raise ValueError('image')
   if tag==b'VP8 ':
    if n<10:raise ValueError('VP8')
    v=take(10);used=10
    if v[0]&1 or v[3:6]!=b'\x9d\x01\x2a':raise ValueError('VP8')
    w,h=struct.unpack_from('<HH',v,6);w&=0x3fff;h&=0x3fff;mode='stratny'
   else:
    if n<5:raise ValueError('VP8L')
    v=take(5);used=5
    if v[0]!=0x2f:raise ValueError('VP8L')
    v=struct.unpack_from('<I',v,1)[0]
    if v>>29:raise ValueError('VP8L version')
    w=(v&0x3fff)+1;h=((v>>14)&0x3fff)+1
    if not canvas:alpha=bool(v&(1<<28))
    mode='bezstratny'
   if not w or not h:raise ValueError('size')
   image=(w,h,mode)
  elif tag==b'ANIM':
   if not animated or n!=6 or anim:raise ValueError('ANIM')
   anim=1
  elif tag==b'ANMF':
   if not animated or not anim or n<16:raise ValueError('ANMF')
   frames+=1
  discard(n-used)
  if n&1 and take(1)!=b'\0':raise ValueError('length')
 if f.read(1):raise ValueError('trailing')
 if animated:
  if not canvas or not anim or not frames:raise ValueError('animation')
  w,h=canvas;mode='animowany'
 else:
  if not image:raise ValueError('image missing')
  w,h,mode=image
  if canvas and canvas!=(w,h):raise ValueError('canvas mismatch')
 if w*h>0xffffffff:raise ValueError('canvas')
 return w,h,mode,alpha,frames
def inspect(b):
 import io
 return inspect_stream(io.BytesIO(b))
def report_stream(f):
 w,h,mode,alpha,frames=inspect_stream(f)
 return f'WebP: {w} × {h} pikseli; tryb {mode}; flaga alfa: '+('tak' if alpha else 'nie')+f'; deklarowane klatki ANMF: {frames}. Szacunek jednego płótna RGBA8: {w*h*4/1048576:.2f} MiB.\nTylko nagłówki RIFF/WebP; bez dekodowania pikseli, sprawdzania przezroczystości, poprawności strumienia i wydajności GPU. Plik bez zmian.'
def report(b):
 import io
 return report_stream(io.BytesIO(b))
def run(w,path):
 p=safe_path(w.root,path,{'.webp'})
 with p.open('rb') as f:return report_stream(f)
