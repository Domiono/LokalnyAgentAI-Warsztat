"""Explicit, non-destructive stereo PCM16 to mono arithmetic average."""
import re,struct,os
from program_adapters import safe_path
from wav_trim057 import LIMIT
def request(text):
 m=re.fullmatch(r'(?iu)(?:zamień|zamien|konwertuj|przekonwertuj)\s+(?:WAV\s+)?([A-Za-z0-9_./-]{1,160}\.wav)\s+na\s+mono\s+(?:jako|do)\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.wav)[?!]?',text.strip())
 return (m[1],m[2]) if m else None
def convert(b):
 if not 44<=len(b)<=LIMIT or b[:4]!=b'RIFF' or b[8:16]!=b'WAVEfmt ' or b[36:40]!=b'data' or struct.unpack_from('<I',b,4)[0]+8!=len(b) or struct.unpack_from('<I',b,16)[0]!=16:raise ValueError('RIFF')
 code,ch,rate,brate,align,bits=struct.unpack_from('<HHIIHH',b,20);n=struct.unpack_from('<I',b,40)[0]
 if code!=1 or ch!=2 or not 8000<=rate<=96000 or bits!=16 or align!=4 or brate!=rate*4 or n+44!=len(b) or n==0 or n%4:raise ValueError('PCM stereo')
 out=bytearray(b[:44])+bytearray(n//2)
 struct.pack_into('<I',out,4,len(out)-8);struct.pack_into('<H',out,22,1);struct.pack_into('<I',out,28,rate*2);struct.pack_into('<H',out,32,2);struct.pack_into('<I',out,40,n//2)
 for i,(l,r) in enumerate(struct.iter_unpack('<hh',memoryview(b)[44:])):
  v=l+r;v=(abs(v)//2)*(-1 if v<0 else 1);struct.pack_into('<h',out,44+2*i,v)
 return bytes(out),n//4,rate,len(b)-len(out)
def report(req,frames,rate,saved):
 return f'Zapisano osobny WAV {req[1]}: stereo → mono, {frames} ramek, {rate} Hz, 16-bit. Oszczędzono {saved} B. Średnia L/R; przeciwfazowe sygnały mogą się osłabić. Bez zmiany tempa i oryginału.'
def run(w,req):
 source=safe_path(w.root,req[0],{'.wav'});dest=safe_path(w.root,req[1],{'.wav'},must_exist=False)
 for i,p in enumerate(dest.parent.iterdir()):
  if i>=2000:raise ValueError('too many files')
  if p.name.casefold()==dest.name.casefold():raise FileExistsError('copy exists')
 with source.open('rb') as f:raw=f.read(LIMIT+1)
 out,*meta=convert(raw)
 with dest.open('xb') as f:f.write(out);f.flush();os.fsync(f.fileno())
 if dest.read_bytes()!=out:raise OSError('verification')
 return report(req,*meta)
