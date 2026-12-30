"""Trim only complete leading/trailing digital-zero frames of simple PCM WAV."""
import re,struct,os
from program_adapters import safe_path
LIMIT=8*1024*1024
def request(text):
 m=re.fullmatch(r'(?iu)(?:przytnij|usuń|usun)\s+(?:cyfrową\s+|cyfrowa\s+)?(?:ciszę|cisze)\s+(?:WAV\s+)?([A-Za-z0-9_./-]{1,160}\.wav)\s+do\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.wav)[?!]?',text.strip())
 return m.groups() if m else None
def trim(b):
 # Only exact canonical PCM fmt/data layout. Hold loop markers/metadata/other chunks.
 if not 44<=len(b)<=LIMIT or b[:4]!=b'RIFF' or b[8:16]!=b'WAVEfmt ' or b[36:40]!=b'data' or struct.unpack_from('<I',b,4)[0]+8!=len(b) or struct.unpack_from('<I',b,16)[0]!=16:raise ValueError('RIFF')
 code,ch,rate,brate,align,bits=struct.unpack_from('<HHIIHH',b,20)
 n=struct.unpack_from('<I',b,40)[0]
 if code!=1 or ch not in (1,2) or not 8000<=rate<=96000 or bits!=16 or align!=2*ch or brate!=rate*align or n+44!=len(b) or not n or n%align:raise ValueError('PCM')
 blank=b'\0'*align;lo=44;hi=len(b)
 while lo<hi and b[lo:lo+align]==blank:lo+=align
 while hi>lo and b[hi-align:hi]==blank:hi-=align
 if lo==hi or (lo==44 and hi==len(b)):raise ValueError('empty/no trim')
 payload=b[lo:hi]
 out=b[:4]+struct.pack('<I',36+len(payload))+b[8:40]+struct.pack('<I',len(payload))+payload
 return out,(lo-44)//align,(len(b)-hi)//align,len(payload)//align,rate
def run(w,req):
 source=safe_path(w.root,req[0],{'.wav'});dest=safe_path(w.root,req[1],{'.wav'},must_exist=False)
 for i,p in enumerate(dest.parent.iterdir()):
  if i>=2000:raise ValueError('too many entries')
  if p.name.casefold()==dest.name.casefold():raise FileExistsError('copy exists')
 with source.open('rb') as f:raw=f.read(LIMIT+1)
 out,lead,tail,frames,rate=trim(raw)
 # Exact explicit target, exclusive create; never replace any existing project file.
 with dest.open('xb') as f:f.write(out);f.flush();os.fsync(f.fileno())
 if dest.read_bytes()!=out:raise OSError('verification')
 return f"Zapisano osobną kopię WAV {req[1]}. Usunięto {lead} zerowych ramek z początku i {tail} z końca; pozostało {frames} ramek przy {rate} Hz. Próbki wewnętrzne zachowane dokładnie. Oryginał bez zmian."
