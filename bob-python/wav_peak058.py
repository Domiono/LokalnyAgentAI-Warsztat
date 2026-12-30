"""Peak normalize simple 16-bit PCM WAV using one integer-ratio gain."""
import re,struct,os
from program_adapters import safe_path
from wav_trim057 import LIMIT
TARGET={1:29203,3:23197,6:16422}
def request(text):
 m=re.fullmatch(r'(?iu)(?:normalizuj|znormalizuj)\s+(?:szczyt\s+)?(?:WAV\s+)?([A-Za-z0-9_./-]{1,160}\.wav)\s+do\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.wav)\s+na\s+-([136])\s*dBFS[?!]?',text.strip());return (m[1],m[2],int(m[3])) if m else None
def convert(b,db):
 if db not in TARGET or not 44<=len(b)<=LIMIT or b[:4]!=b'RIFF' or b[8:16]!=b'WAVEfmt ' or b[36:40]!=b'data' or struct.unpack_from('<I',b,4)[0]+8!=len(b) or struct.unpack_from('<I',b,16)[0]!=16:raise ValueError('RIFF')
 code,ch,rate,brate,align,bits=struct.unpack_from('<HHIIHH',b,20);n=struct.unpack_from('<I',b,40)[0]
 if code!=1 or ch not in (1,2) or not 8000<=rate<=96000 or bits!=16 or align!=2*ch or brate!=rate*align or n+44!=len(b) or not n or n%align:raise ValueError('PCM')
 peak=rails=0
 for (v,) in struct.iter_unpack('<h',memoryview(b)[44:]):peak=max(peak,abs(v));rails+=v in (-32768,32767)
 if peak==0:raise ValueError('silence')
 target=TARGET[db];out=bytearray(b)
 for i,(v,) in enumerate(struct.iter_unpack('<h',memoryview(b)[44:])):
  scaled=(abs(v)*target+peak//2)//peak;struct.pack_into('<h',out,44+2*i,-scaled if v<0 else scaled)
 if max(abs(v[0]) for v in struct.iter_unpack('<h',memoryview(out)[44:]))!=target:raise ValueError('verify')
 return bytes(out),peak,target,rails,n//align,rate,ch

def report(req,peak,target,rails,frames,rate,ch):
 return f'Zapisano osobny WAV {req[1]}: szczyt {peak} → {target} (około -{req[2]} dBFS), {frames} ramek, {rate} Hz, kanały {ch}. Wspólne wzmocnienie obu kanałów, bez nowych przekroczeń zakresu. '+(f'W oryginale {rails} próbek na granicy zakresu; nie odtwarzam utraconych danych. ' if rails else '')+'Normalizacja szczytowa, nie LUFS ani poprawa jakości głosu. Oryginał bez zmian.'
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
