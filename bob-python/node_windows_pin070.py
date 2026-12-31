"""Explicit verified official Node Windows x64 runtime provisioning for local geometry.
No downloads, npm scripts, PATH lookup, remote service, or arbitrary HTTP input.
"""
from pathlib import Path
import hashlib,os,re,shutil,stat,subprocess,tempfile,zipfile
VERSION='v24.24.0'
BASE='https://nodejs.org/dist/'+VERSION+'/'
OFFICIAL_MANIFEST_SHA='b32739fdcdf461db1b6a446350f9fbc8fe147e65bc38976015c6553181de21cb'
ZIP_NAME='node-'+VERSION+'-win-x64.zip'
ZIP_SHA='97cde0e6f2bfc44422cdb37ea507ca06f257b8bd70852ee532d44684e46561fc'
ZIP_BYTES=37858374
EXE_SHA='48d1892809ac34d21aed7b21b3fbf6d6a4273b34a6637215e02f2d8fcefcb38e'
EXE_BYTES=91081032
TAG_LICENSE_SHA='0d3371e921ea91519c5fb046f169eb2fb3ac3a9cee53d06a7e87604425dc491b'
TAG_LICENSE_BYTES=157609
# Official Windows ZIP distributes the complete identical notices with CRLF.
# Verify the actual distributed bytes; do not normalize at runtime.
LICENSE_SHA='64baf6633cdbe45fcb8c0cabcb9c278b325b1ff1f828b51481d4e4e2b4c8c7c6'
LICENSE_BYTES=160555
def need(b):
 if not b:raise ValueError("Nie potwierdziłem oficjalnego lokalnego Node.js lub licencji. Warsztat pozostaje wyłączony.")
def hfile(p,expected_size):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size==expected_size)
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):
   n+=len(b);need(n<=expected_size);h.update(b)
 need(n==expected_size);return h.hexdigest()
def verify_files(root):
 from geometry_package070 import safe
 root,_=safe(root,True);need({p.name for p in root.iterdir()}=={'node.exe','LICENSE'})
 node=root/'node.exe';license=root/'LICENSE';safe(node);safe(license)
 need(hfile(node,EXE_BYTES)==EXE_SHA and hfile(license,LICENSE_BYTES)==LICENSE_SHA)
 return node
def provision_local(approved_zip,approved_dest):
 """Call only after explicit user/operator chooses local official archive + protected destination."""
 src=Path(approved_zip);dest=Path(approved_dest)
 need(src.name==ZIP_NAME and hfile(src,ZIP_BYTES)==ZIP_SHA and not dest.exists() and dest.parent.is_dir() and not dest.parent.is_symlink())
 # Extract only two exact members; no install script, no npm, no archive paths trusted as destination.
 prefix='node-'+VERSION+'-win-x64/'
 tmp=Path(tempfile.mkdtemp(prefix='.bob-node070-',dir=dest.parent))
 try:
  with zipfile.ZipFile(src) as z:
   names=z.namelist()
   for member,n,size,digest in ((prefix+'node.exe','node.exe',EXE_BYTES,EXE_SHA),(prefix+'LICENSE','LICENSE',LICENSE_BYTES,LICENSE_SHA)):
    need(names.count(member)==1);info=z.getinfo(member)
    need(not info.is_dir() and not stat.S_ISLNK(info.external_attr>>16) and not info.flag_bits&1 and info.file_size==size)
    h=hashlib.sha256();nbytes=0
    with z.open(info) as i,(tmp/n).open('xb') as o:
     for b in iter(lambda:i.read(1024*1024),b''):
      nbytes+=len(b);need(nbytes<=size);h.update(b);o.write(b)
    need(nbytes==size and h.hexdigest()==digest)
  verify_files(tmp);need(not dest.exists());tmp.rename(dest)
  return verify_files(dest)
 finally:
  if tmp.exists():shutil.rmtree(tmp)
def verified_windows_runtime(root):
 """Trusted packaging/launcher host only. Execute only after exact file and license verification."""
 need(os.name=='nt')
 node=verify_files(root)
 from geometry_package070 import clean_node_env
 r=subprocess.run([str(node.resolve()),'--version'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=8,check=False,env=clean_node_env(),cwd=str(node.parent.resolve()))
 need(r.returncode==0 and r.stdout.decode('ascii','strict').strip()==VERSION)
 return node.resolve(),EXE_SHA
