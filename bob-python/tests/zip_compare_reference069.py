"""Read-only bounded APK/ZIP central-directory comparison, no extraction."""
import re,struct
from program_adapters import safe_path
MAX_ENTRIES=20000;MAX_CD=4*1024*1024
PATH=r'([A-Za-z0-9_./-]{1,160}\.(?:apk|zip))'
def request(text):
 m=re.fullmatch(r'(?iu)por(?:ó|o)wnaj\s+(?:archiwa|pakiety|pliki ZIP|pliki APK)\s+'+PATH+r'\s+(?:i|z)\s+'+PATH+r'[?!]?',text.strip())
 return (m[1],m[2]) if m else None
def index(read,size):
 if not 22<=size<=2**31:raise ValueError('size')
 tail=read(max(0,size-65557),min(size,65557));idx=len(tail)
 while True:
  idx=tail.rfind(b'PK\x05\x06',0,idx)
  if idx<0:raise ValueError('eocd')
  if len(tail)-idx>=22 and idx+22+struct.unpack_from('<H',tail,idx+20)[0]==len(tail):break
 disk,cd_disk,on_disk,count,cd_size,cd_offset=struct.unpack_from('<HHHHII',tail,idx+4)
 if disk or cd_disk or on_disk!=count or count>MAX_ENTRIES or cd_size>MAX_CD or cd_offset+cd_size!=size-len(tail)+idx:raise ValueError('unsupported')
 buf=read(cd_offset,cd_size);pos=0;seen=set();rows={}
 for _ in range(count):
  if pos+46>len(buf) or buf[pos:pos+4]!=b'PK\x01\x02':raise ValueError('entry')
  made,_,flags,method=struct.unpack_from('<HHHH',buf,pos+4);crc,c,u=struct.unpack_from('<III',buf,pos+16);nl,xl,cl,disk_start=struct.unpack_from('<HHHH',buf,pos+28);external,local=struct.unpack_from('<II',buf,pos+38);end=pos+46+nl+xl+cl
  if not 1<=nl<=240 or end>len(buf) or disk_start or c==0xffffffff or u==0xffffffff or local>=cd_offset or flags&1 or method not in (0,8) or made>>8==3 and (external>>16)&0xf000==0xa000:raise ValueError('unsupported entry')
  name=buf[pos+46:pos+46+nl].decode('utf-8' if flags&0x800 else 'ascii','strict');pos=end
  bare=name.rstrip('/');parts=bare.split('/')
  if name.startswith('/') or '\\' in name or ':' in name or any(x in ('','.','..') or any(ord(ch)<32 or ord(ch)==127 for ch in x) for x in parts) or bare.lower() in seen:raise ValueError('unsafe or duplicate')
  seen.add(bare.lower())
  if not name.endswith('/'):rows[name]=(u,crc)
 if pos!=len(buf):raise ValueError('directory size')
 return rows
def report(a,b):
 add=sorted(b.keys()-a.keys());remove=sorted(a.keys()-b.keys());changed=sorted(k for k in a.keys()&b.keys() if a[k]!=b[k]);same=len(a.keys()&b.keys())-len(changed)
 out=[f'Porównanie metadanych archiwów: dodane {len(add)}, usunięte {len(remove)}, zmienione {len(changed)}, zgodne rozmiarem i CRC-32 {same}.']
 for title,rows in [('Dodane',add),('Usunięte',remove),('Zmienione',changed)]:
  if rows:out.append(title+': '+', '.join(k[:100] for k in rows[:8])+(' (lista skrócona)' if len(rows)>8 else ''))
 out.append('Tylko katalog centralny, bez rozpakowania; zgodny rozmiar i CRC-32 nie dowodzą identyczności bajtów, podpisu ani bezpieczeństwa.')
 return '\n'.join(out)
def read_index(w,path):
 p=safe_path(w.root,path,{'.apk','.zip'})
 with p.open('rb') as f:
  f.seek(0,2);size=f.tell()
  def read(off,n):
   f.seek(off);b=f.read(n)
   if len(b)!=n:raise ValueError('read')
   return b
  return index(read,size)
def run(w,a,b):return report(read_index(w,a),read_index(w,b))
