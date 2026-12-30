"""Inspect bounded ZIP central-directory metadata without extraction or decompression."""
import re,struct
from program_adapters import safe_path
MAX_CD=2*1024*1024
MAX_ENTRIES=1000
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:zawartość|zawartosc|metadane|bezpieczeństwo|bezpieczenstwo)\s+(?:archiwum|zip)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.zip)[?!]?",text.strip())
 return m[1] if m else None
def inspect(read,size):
 if size<22 or size>2**31:raise ValueError("size")
 tail=read(max(0,size-65557),min(size,65557));idx=len(tail)
 while True:
  idx=tail.rfind(b"PK\x05\x06",0,idx)
  if idx<0:raise ValueError("EOCD")
  if len(tail)-idx>=22 and idx+22+struct.unpack_from("<H",tail,idx+20)[0]==len(tail):break
 disk,cd_disk,on_disk,count,cd_size,cd_offset=struct.unpack_from("<HHHHII",tail,idx+4)
 eocd=size-len(tail)+idx
 if disk or cd_disk or on_disk!=count or count>MAX_ENTRIES or cd_size>MAX_CD or cd_offset+cd_size!=eocd:raise ValueError("unsupported")
 buf=read(cd_offset,cd_size);pos=0;names=set();unsafe=dupes=encrypted=symlinks=unusual=high=dirs=0;compressed=plain=0
 for _ in range(count):
  if pos+46>len(buf) or buf[pos:pos+4]!=b"PK\x01\x02":raise ValueError("central entry")
  made,needed,flags,method=struct.unpack_from("<HHHH",buf,pos+4)
  c,u=struct.unpack_from("<II",buf,pos+20);nl,xl,cl,disk_start=struct.unpack_from("<HHHH",buf,pos+28)
  external,local=struct.unpack_from("<II",buf,pos+38)
  end=pos+46+nl+xl+cl
  if not nl or end>len(buf) or disk_start or c==0xffffffff or u==0xffffffff or local>=cd_offset:raise ValueError("entry")
  raw=buf[pos+46:pos+46+nl];pos=end
  try:name=raw.decode("utf-8" if flags&0x800 else "ascii","strict")
  except UnicodeError:name=None
  if name is None:unusual+=1
  else:
   n=name.replace("\\","/");parts=n.rstrip("/").split("/")
   if n.startswith("/") or re.match(r"^[A-Za-z]:",n) or any(p in ("",".","..") or any(ord(ch)<32 for ch in p) for p in parts) or ":" in n:unsafe+=1
   folded=n.rstrip("/").lower()
   if folded in names:dupes+=1
   names.add(folded)
   if n.endswith("/"):dirs+=1
  if flags&1:encrypted+=1
  if made>>8==3 and (external>>16)&0xf000==0xa000:symlinks+=1
  if method not in (0,8):unusual+=1
  if u>10*1024*1024 and u>100*max(1,c):high+=1
  compressed+=c;plain+=u
 if pos!=len(buf):raise ValueError("directory size")
 return (count,dirs,compressed,plain,unsafe,dupes,encrypted,symlinks,unusual,high)
def report(stats):
 count,dirs,c,u,unsafe,dupes,encrypted,symlinks,unusual,high=stats
 return f"ZIP: {count} wpisów, katalogi {dirs}. Zadeklarowane rozmiary: skompresowane {c} B, po rozpakowaniu {u} B.\nOstrzeżenia: ścieżki ryzykowne {unsafe}, powtórzone nazwy bez rozróżnienia wielkości liter {dupes}, szyfrowane {encrypted}, dowiązania {symlinks}, nieobsługiwane kodowania/metody {unusual}, bardzo duży deklarowany współczynnik kompresji {high}.\nTo tylko metadane katalogu centralnego; nie rozpakowywałem ani nie weryfikowałem danych plików. Brak ostrzeżeń nie gwarantuje bezpieczeństwa."
def run(w,path):
 p=safe_path(w.root,path,{".zip"})
 with p.open("rb") as f:
  f.seek(0,2);size=f.tell()
  def read(offset,n):
   f.seek(offset);b=f.read(n)
   if len(b)!=n:raise ValueError("read")
   return b
  return report(inspect(read,size))
