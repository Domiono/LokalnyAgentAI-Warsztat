"""QA-only official fixed SDK/test jar downloader. No installed app/user-data access."""
import hashlib,io,os,shutil,stat,sys,urllib.request,zipfile
from pathlib import Path,PurePosixPath
P=('https://dl.google.com/android/repository/platform-35_r02.zip',64273788,'0bb560a90a7a2cbd0dd8348224d518b638fe7949','0988cacad01b38a18a47bac14a0695f246bc76c1b06c0eeb8eb0dc825ab0c8e0')
BWIN=('https://dl.google.com/android/repository/build-tools_r36_windows.zip',58699878,'f16ccffd34de8790dede813a6c7d8e2c11a27b50',None)
BLINUX=('https://dl.google.com/android/repository/build-tools_r36_linux.zip',63737259,'b0b6376977657e8ad9b969bacf4093601da2c6fb','5d9ac77fb6ff43d9da518a337b4fcf8f9097113df531d99ccefe80ef7ce8250b')
JSON_URL='https://repo.maven.apache.org/maven2/org/json/json/20240303/json-20240303.jar'
JSON_HASH='3cf6cd6892e32e2b4c1c39e0f52f5248a2f5b37646fdfbb79a66b46b618414ed'
PLATFORM_HASH='4566663c3876e022b4fa4ced8c8697c4ab1688267f090114fd92d027b32e619b'
def download(url,size,sha1,sha256,dest):
 h1=hashlib.sha1();h2=hashlib.sha256();count=0
 with urllib.request.urlopen(url,timeout=60) as r,dest.open('wb') as out:
  while True:
   b=r.read(65536)
   if not b:break
   count+=len(b);assert count<=size,'download exceeds exact bound';out.write(b);h1.update(b);h2.update(b)
 assert count==size and (sha1 is None or h1.hexdigest()==sha1) and (sha256 is None or h2.hexdigest()==sha256)
 print('PASS official verified download',dest.name,count,h2.hexdigest(),flush=True)
def unpack(raw,target):
 target.mkdir()
 with zipfile.ZipFile(raw) as z:
  assert len(z.infolist())<=20000 and sum(i.file_size for i in z.infolist())<=512*1024*1024
  seen=set()
  for i in z.infolist():
   n=i.filename;parts=PurePosixPath(n).parts
   assert parts and not n.startswith('/') and '\\' not in n and ':' not in n and not any(x in ('.','..','') for x in parts) and n not in seen and not stat.S_ISLNK(i.external_attr>>16),n
   seen.add(n)
  z.extractall(target)
 if os.name!='nt':
  for n in ('aapt2','zipalign'):
   for p in target.rglob(n):
    if p.is_file():p.chmod(0o755)
def main():
 root=Path(sys.argv[1]).resolve();root.mkdir(parents=True,exist_ok=False)
 p=root/'platform.zip';b=root/'build-tools.zip';j=root/'json-20240303.jar'
 download(*P,p);download(*(BWIN if os.name=='nt' else BLINUX),b);download(JSON_URL,78332,None,JSON_HASH,j)
 unpack(p,root/'platforms');unpack(b,root/'build-tools')
 platform=root/'platforms/android-35/android.jar';assert platform.is_file() and hashlib.sha256(platform.read_bytes()).hexdigest()==PLATFORM_HASH
 props=[x for x in (root/'build-tools').rglob('source.properties') if 'Pkg.Revision=36.0.0' in x.read_text('utf-8').replace(' ','')]
 assert len(props)==1
 target=root/'build-tools/36.0.0'
 if props[0].parent!=target:props[0].parent.rename(target)
 assert all((target/n).is_file() for n in ('lib/d8.jar','lib/apksigner.jar','aapt2.exe' if os.name=='nt' else 'aapt2','zipalign.exe' if os.name=='nt' else 'zipalign'))
 print('PASS exact API35 platform and Build Tools36 ready; test org.json not bundled',flush=True)
if __name__=='__main__':main()
