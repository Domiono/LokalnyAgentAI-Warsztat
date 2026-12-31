"""Bounded PCM WAV inspection. No playback, conversion, or source modification."""
import math,re,struct
from program_adapters import safe_path
LIMIT=8*1024*1024
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|przeanalizuj)\s+(?:(?:metadane|parametry(?: techniczne)?)\s+)?(?:dźwięk|dzwiek|audio|wav)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.wav)[?!]?",text.strip())
 return m.group(1) if m else None
def report(raw):
 if not 44<=len(raw)<=LIMIT or raw[:4]!=b'RIFF' or raw[8:12]!=b'WAVE' or struct.unpack_from('<I',raw,4)[0]+8!=len(raw):raise ValueError("RIFF")
 pos=12;fmt=data=None
 while pos<len(raw):
  if pos+8>len(raw):raise ValueError("chunk")
  kind,n=struct.unpack_from('<4sI',raw,pos);start=pos+8;end=start+n;pos=end+(n&1)
  if pos>len(raw):raise ValueError("length")
  if kind==b'fmt ':
   if fmt is not None or n!=16:raise ValueError("fmt")
   fmt=struct.unpack_from('<HHIIHH',raw,start)
  elif kind==b'data':
   if data is not None or fmt is None:raise ValueError("data")
   data=(start,end)
 if fmt is None or data is None:raise ValueError("missing")
 code,channels,rate,byte_rate,align,bits=fmt
 start,end=data
 if code!=1 or channels not in (1,2) or not 8000<=rate<=96000 or bits!=16 or align!=2*channels or byte_rate!=rate*align or end==start or (end-start)%align:raise ValueError("PCM")
 count=(end-start)//2;peak=squares=rails=0
 for (v,) in struct.iter_unpack('<h',memoryview(raw)[start:end]):
  peak=max(peak,abs(v));squares+=v*v;rails+=v in (-32768,32767)
 result=(f"WAV PCM 16-bit: {channels} kanał(y), {rate} Hz, {(end-start)/byte_rate:.3f} s; "
         f"próbki {count}; szczyt {peak/32768*100:.2f}%; RMS {math.sqrt(squares/count)/32768*100:.2f}%; próbki na granicy zakresu {rails}.")
 return result+"\nTo pomiar cyfrowych próbek, nie ocena głośności odsłuchowej ani dowód przesterowania. Plik bez zmian."
def report_stream(f):
 # The RIFF size is authoritative, but every declared byte and EOF are
 # checked. Unknown chunks are drained, never skipped via unchecked seek.
 def exact(n):
  b=f.read(n)
  if len(b)!=n:raise ValueError("length")
  return b
 head=exact(12);size=struct.unpack_from('<I',head,4)[0]+8
 if not 44<=size<=LIMIT or head[:4]!=b'RIFF' or head[8:12]!=b'WAVE':raise ValueError("RIFF")
 pos=12;fmt=None;data=None;peak=squares=rails=count=0
 while pos<size:
  if size-pos<8:raise ValueError("chunk")
  kind,n=struct.unpack('<4sI',exact(8));pos+=8
  if n+(n&1)>size-pos:raise ValueError("length")
  if kind==b'fmt ':
   if fmt is not None or n!=16:raise ValueError("fmt")
   fmt=struct.unpack('<HHIIHH',exact(16))
  elif kind==b'data':
   if data is not None or fmt is None:raise ValueError("data")
   code,channels,rate,byte_rate,align,bits=fmt
   if code!=1 or channels not in (1,2) or not 8000<=rate<=96000 or bits!=16 or align!=2*channels or byte_rate!=rate*align or n==0 or n%align:raise ValueError("PCM")
   data=n;count=n//2;left=n
   while left:
    block=exact(min(left,65536));left-=len(block)
    for (v,) in struct.iter_unpack('<h',block):peak=max(peak,abs(v));squares+=v*v;rails+=v in (-32768,32767)
  else:
   left=n
   while left:
    block=exact(min(left,65536));left-=len(block)
  if n&1:exact(1)
  pos+=n+(n&1)
 if fmt is None or data is None or f.read(1):raise ValueError("missing or trailing")
 result=(f"WAV PCM 16-bit: {channels} kanał(y), {rate} Hz, {data/byte_rate:.3f} s; "
         f"próbki {count}; szczyt {peak/32768*100:.2f}%; RMS {math.sqrt(squares/count)/32768*100:.2f}%; próbki na granicy zakresu {rails}.")
 return result+"\nTo pomiar cyfrowych próbek, nie ocena głośności odsłuchowej ani dowód przesterowania. Plik bez zmian."
def run(w,path):
 p=safe_path(w.root,path,{'.wav'})
 with p.open('rb') as f:return report_stream(f)
