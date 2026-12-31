"""Fixed licensed geometry package; exact paths/bytes before any execution."""
import hashlib,os,stat
from pathlib import Path
ENGINE=('geometry.mjs',4828,'f525bd0c345aa9346268e32586afb85cea4b283594e64883bf4ed634ee21f80a')
DEPS={
 'manifold.js':(87465,'9219875177004a22843907ab8614dcc90f92e615f875a3d92d4ee928c0d6a56d'),
 'manifold.wasm':(601953,'9d749c9e04e6c2af502f2748b4f2fc667e10ecb10ed04ecd63148d8a8f001695'),
 'LICENSE':(11357,'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4'),
 'package.json':(3529,'9a7c8f3d1b6f5508f003635d705a22c13f725a59de669b04a2be8c935e2540d8')}
def need(ok):
 if not ok:raise ValueError('Nie potwierdziłem lokalnego pakietu geometrii. Warsztat pozostaje wyłączony.')
def safe(path,directory=False):
 p=Path(path);s=p.lstat()
 need(not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0x400))
 need(stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode))
 return p,s
def pinned(path,size,digest):
 p,s=safe(path);need(s.st_size==size);h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):
   n+=len(b);need(n<=size);h.update(b)
 need(n==size and h.hexdigest()==digest)
 return p
def verify_geometry_package(script):
 script=Path(script);need(script.name==ENGINE[0])
 root,_=safe(script.parent,True);pinned(script,*ENGINE[1:])
 package,_=safe(root/'package',True)
 need({x.name for x in package.iterdir()}==set(DEPS))
 for n,(size,digest) in DEPS.items():pinned(package/n,size,digest)
 return script
def packaged_layout(app_root):
 # Private launcher supplies its own lexical module directory, never a request.
 root,_=safe(app_root,True);geo,_=safe(root/'geometry',True);runtime,_=safe(geo/'node-runtime',True)
 from node_windows_pin070 import verify_files
 verify_files(runtime);script=verify_geometry_package(geo/'geometry.mjs')
 return runtime,script
def clean_node_env():
 # Do not let inherited NODE_OPTIONS/require/loader or NODE_PATH add code.
 return {k:v for k,v in os.environ.items() if not k.upper().startswith(('NODE_','NPM_'))}
