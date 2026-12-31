"""Static descriptor check of actual SDK stub jar; not a Java compile."""
from pathlib import Path
import struct,zipfile,hashlib,sys
def methods(d):
 assert d[:4]==b'\xca\xfe\xba\xbe'
 n=struct.unpack_from('>H',d,8)[0];q=10;cp={};i=1
 while i<n:
  tag=d[q];q+=1
  if tag==1:
   l=struct.unpack_from('>H',d,q)[0];q+=2
   cp[i]=d[q:q+l].decode('utf8','replace');q+=l
  elif tag in (3,4):q+=4
  elif tag in (5,6):q+=8;i+=1
  elif tag in (7,8,16,19,20):q+=2
  elif tag in (9,10,11,12,17,18):q+=4
  elif tag==15:q+=3
  else:raise ValueError(tag)
  i+=1
 q+=6;iface=struct.unpack_from('>H',d,q)[0];q+=2+iface*2
 def member(q):
  flags,name,desc,attrs=struct.unpack_from('>4H',d,q);q+=8
  for _ in range(attrs):
   a,l=struct.unpack_from('>HI',d,q);q+=6+l
  return q,(cp.get(name),cp.get(desc))
 fields=struct.unpack_from('>H',d,q)[0];q+=2
 for _ in range(fields):q,_=member(q)
 count=struct.unpack_from('>H',d,q)[0];q+=2
 ms=[]
 for _ in range(count):q,m=member(q);ms.append(m)
 return ms
def main(p):
 with zipfile.ZipFile(p) as z:
  wants=[('android/os/Debug.class',('getPss','()J')),('android/os/BaseBundle.class',('putLong','(Ljava/lang/String;J)V')),('android/os/BaseBundle.class',('getLong','(Ljava/lang/String;)J')),('android/os/Process.class',('killProcess','(I)V')),('android/os/IBinder.class',('linkToDeath','(Landroid/os/IBinder$DeathRecipient;I)V'))]
  for name,want in wants:
   assert want in methods(z.read(name)),(name,want)
   print(name,want,'actual SDK descriptor PASS')
 print('SDK jar SHA256',hashlib.sha256(p.read_bytes()).hexdigest())
 print('No local javac/NDK/JNI compilation or runtime; app proposal only.')
if __name__=='__main__':main(Path(sys.argv[1]))
