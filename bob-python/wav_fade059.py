"""Non-destructive linear edge fade on user-provided simple PCM16 WAV."""
import re,struct,os
from program_adapters import safe_path
from wav_trim057 import LIMIT
def request(text):
 m=re.fullmatch(r'(?iu)(?:dodaj|zrób|zrob)\s+(?:wyciszenie|fade)\s+(?:początku i końca|poczatku i konca)\s+([0-9]{1,4})\s*ms\s+w\s+([A-Za-z0-9_./-]{1,160}\.wav)\s+jako\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.wav)[?!]?',text.strip())
 return (m[2],m[3],int(m[1])) if m else None
def convert(b,ms):
 if not 44<=len(b)<=LIMIT or b[:4]!=b'RIFF' or b[8:16]!=b'WAVEfmt ' or b[36:40]!=b'data' or struct.unpack_from('<I',b,4)[0]+8!=len(b) or struct.unpack_from('<I',b,16)[0]!=16:raise ValueError('RIFF')
 code,ch,rate,brate,align,bits=struct.unpack_from('<HHIIHH',b,20);n=struct.unpack_from('<I',b,40)[0]
 if code!=1 or ch not in (1,2) or not 8000<=rate<=96000 or bits!=16 or align!=2*ch or brate!=rate*align or n+44!=len(b) or n==0 or n%align or not 1<=ms<=5000:raise ValueError('PCM')
 frames=n//align;fade=rate*ms//1000
 if fade<2 or 2*fade>frames:raise ValueError('fade overlaps')
 out=bytearray(b);den=fade-1
 for i in range(fade):
  for frame in (i,frames-1-i):
   for j in range(ch):
    off=44+frame*align+2*j;v=struct.unpack_from('<h',b,off)[0];q=abs(v)*i//den;struct.pack_into('<h',out,off,-q if v<0 else q)
 return bytes(out),frames,rate,fade
def report(req,frames,rate,fade):
 return f'Zapisano osobny WAV {req[1]}: liniowe narastanie i wyciszenie po {req[2]} ms ({fade} ramek na brzeg), {frames} ramek, {rate} Hz. Pierwsza i ostatnia próbka każdego kanału mają zero. Bez zmiany długości, tempa ani oryginału.'
def run(w,req):
 source=safe_path(w.root,req[0],{'.wav'});dest=safe_path(w.root,req[1],{'.wav'},must_exist=False)
 for i,p in enumerate(dest.parent.iterdir()):
  if i>=2000:raise ValueError('too many files')
  if p.name.casefold()==dest.name.casefold():raise FileExistsError('copy exists')
 with source.open('rb') as f:raw=f.read(LIMIT+1)
 out,*meta=convert(raw,req[2])
 with dest.open('xb') as f:f.write(out);f.flush();os.fsync(f.fileno())
 if dest.read_bytes()!=out:raise OSError('verification')
 return report(req,*meta)
