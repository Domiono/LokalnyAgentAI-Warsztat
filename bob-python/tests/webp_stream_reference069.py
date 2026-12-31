"""Bounded read-only WebP RIFF canvas and feature metadata, not pixel decoding."""
import re,struct
from program_adapters import safe_path
LIMIT=8*1024*1024
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:metadane|wymiary|rozmiar)\s+WebP\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.webp)[?!]?',text.strip())
 return m[1] if m else None
def inspect(b):
 if not 20<=len(b)<=LIMIT or b[:4]!=b'RIFF' or b[8:12]!=b'WEBP' or struct.unpack_from('<I',b,4)[0]+8!=len(b):raise ValueError('RIFF')
 pos=12;canvas=None;alpha=False;animated=False;image=None;frames=0;anim=0;chunks=0
 while pos<len(b):
  if pos+8>len(b) or chunks>=256:raise ValueError('chunk')
  tag,n=struct.unpack_from('<4sI',b,pos);start=pos+8;end=start+n;pos=end+(n&1);chunks+=1
  if pos>len(b) or n&1 and b[end]!=0:raise ValueError('length')
  if tag==b'VP8X':
   if chunks!=1 or n!=10 or b[start]&0xc1 or any(b[start+1:start+4]):raise ValueError('VP8X')
   flag=b[start];alpha=bool(flag&16);animated=bool(flag&2);canvas=(int.from_bytes(b[start+4:start+7],'little')+1,int.from_bytes(b[start+7:start+10],'little')+1)
  elif tag in (b'VP8 ',b'VP8L'):
   if image or animated:raise ValueError('image')
   if tag==b'VP8 ':
    if n<10 or b[start]&1 or b[start+3:start+6]!=b'\x9d\x01\x2a':raise ValueError('VP8')
    w,h=struct.unpack_from('<HH',b,start+6);w&=0x3fff;h&=0x3fff;mode='stratny'
   else:
    if n<5 or b[start]!=0x2f:raise ValueError('VP8L')
    v=struct.unpack_from('<I',b,start+1)[0]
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
 if animated:
  if not canvas or not anim or not frames:raise ValueError('animation')
  w,h=canvas;mode='animowany'
 else:
  if not image:raise ValueError('image missing')
  w,h,mode=image
  if canvas and canvas!=(w,h):raise ValueError('canvas mismatch')
 if w*h>0xffffffff:raise ValueError('canvas')
 return w,h,mode,alpha,frames
def report(b):
 w,h,mode,alpha,frames=inspect(b)
 return f'WebP: {w} × {h} pikseli; tryb {mode}; flaga alfa: '+('tak' if alpha else 'nie')+f'; deklarowane klatki ANMF: {frames}. Szacunek jednego płótna RGBA8: {w*h*4/1048576:.2f} MiB.\nTylko nagłówki RIFF/WebP; bez dekodowania pikseli, sprawdzania przezroczystości, poprawności strumienia i wydajności GPU. Plik bez zmian.'
def run(w,path):
 p=safe_path(w.root,path,{'.webp'})
 with p.open('rb') as f:return report(f.read(LIMIT+1))
