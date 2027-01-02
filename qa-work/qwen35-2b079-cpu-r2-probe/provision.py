"""One exact publisher archive and one exact approved model; no alternate downloads."""
import argparse,hashlib,json,os,pathlib,platform,re,shutil,stat,subprocess,sys,tarfile,urllib.request,urllib.parse,struct
ROOT=pathlib.Path(__file__).resolve().parent
RUNTIME='llama-b13368-bin-ubuntu-x64.tar.gz'
MODEL='Qwen3.5-2B-Q4_K_M.gguf'
PINS={
 'runtime':(RUNTIME,24501903,'20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83','https://github.com/ggml-org/llama.cpp/releases/download/b13368/'+RUNTIME,{'github.com','release-assets.githubusercontent.com'}),
 'model':(MODEL,1280835840,'aaf42c8b7c3cab2bf3d69c355048d4a0ee9973d48f16c731c0520ee914699223','https://huggingface.co/unsloth/Qwen3.5-2B-GGUF/resolve/802854bfd388ed92748de119df31327962811548/'+MODEL,{'huggingface.co','us.aws.cdn.hf.co','cas-bridge.xethub.hf.co'})}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(kind):
 name,size,h,*_=PINS[kind];p=ROOT/name;st=p.lstat();assert stat.S_ISREG(st.st_mode) and not p.is_symlink() and p.resolve()==p and st.st_size==size and sha(p)==h
 return p
def cpus(s):
 if not re.fullmatch(r'\d+(?:-\d+)?(?:,\d+(?:-\d+)?)*',s):raise ValueError('CPU metadata format')
 ids=set()
 for part in s.split(','):
  a,*b=map(int,part.split('-'));last=b[0] if b else a
  if last<a or last>65535 or ids.intersection(range(a,last+1)):raise ValueError('CPU metadata invalid')
  ids.update(range(a,last+1))
 return ids
def preflight():
 assert platform.system()=='Linux' and platform.machine()=='x86_64' and sys.version_info>=(3,11)
 lib,version=platform.libc_ver();assert lib=='glibc' and tuple(map(int,version.split('.')[:2]))>=(2,31)
 cpu={k:cpus(pathlib.Path('/sys/devices/system/cpu',k).read_text().strip()) for k in ('online','possible','present')}
 affinity=os.sched_getaffinity(0);assert cpu['online']<=cpu['present']<=cpu['possible'] and len(affinity)>=4 and affinity<=cpu['online']
 assert pathlib.Path('/proc/cpuinfo').stat().st_mode and shutil.disk_usage(ROOT).free>4*1024**3
 print('BOB079_CPU_PREFLIGHT '+json.dumps({'status':'PASS','glibc':version,'online':len(cpu['online']),'present':len(cpu['present']),'possible':len(cpu['possible']),'affinity':len(affinity),'python':platform.python_version(),'disk_free':shutil.disk_usage(ROOT).free}),flush=True)
def check_url(url,hosts):
 u=urllib.parse.urlsplit(url)
 if u.scheme!='https' or u.hostname not in hosts or u.username or u.password or u.port not in (None,443):raise ValueError('unapproved redirect host')
class Redirect(urllib.request.HTTPRedirectHandler):
 def __init__(self,hosts):self.hosts=hosts;self.count=0;self.observed=set()
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.count+=1
  if self.count>3:raise ValueError('redirect count')
  check_url(newurl,self.hosts);self.observed.add(urllib.parse.urlsplit(newurl).hostname)
  return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(kind):
 preflight()
 name,size,h,url,hosts=PINS[kind];dest=ROOT/name
 if kind=='model':
  proof=ROOT/'runtime-preflight.json';assert proof.is_file() and not proof.is_symlink();j=json.loads(proof.read_bytes());assert j['status']=='PASS_EXACT_OFFLINE_RUNTIME' and j['archive_sha256']==PINS['runtime'][2] and j['build']=='b13368' and j['no_model'] is True
 check_url(url,hosts);assert not dest.exists() and not dest.is_symlink()
 redirect=Redirect(hosts);opener=urllib.request.build_opener(redirect);n=0;digest=hashlib.sha256();fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:
  with os.fdopen(fd,'wb') as out,opener.open(urllib.request.Request(url,headers={'Accept-Encoding':'identity','User-Agent':'Bob-offline-synthetic-qa/1'}),timeout=90) as r:
   check_url(r.geturl(),hosts)
   if r.status!=200 or r.headers.get('Content-Encoding','identity')!='identity' or int(r.headers.get('Content-Length','-1'))!=size:raise ValueError('publisher length/status mismatch')
   while True:
    chunk=r.read(1024*1024)
    if not chunk:break
    n+=len(chunk)
    if n>size:raise ValueError('oversized input')
    digest.update(chunk);out.write(chunk)
   out.flush();os.fsync(out.fileno())
 except Exception as e:
  dest.unlink(missing_ok=True);raise RuntimeError('HOLD publisher fetch: '+type(e).__name__) from None
 if n!=size or digest.hexdigest()!=h:dest.unlink();raise RuntimeError('HOLD publisher digest/length')
 print('BOB079_PUBLISHER_PIN '+json.dumps({'pin':'PASS','name':name,'bytes':n,'sha256':h,'redirects':redirect.count,'redirect_hosts':sorted(redirect.observed)}),flush=True)
def rel(name):
 if name.startswith('./'):name=name[2:]
 p=pathlib.PurePosixPath(name.rstrip('/'))
 if not name or not p.parts or p.is_absolute() or any(x in ('.','..','') or '\\' in x or ':' in x or len(x)>200 for x in p.parts) or p.as_posix()!=name.rstrip('/'):raise ValueError('archive path')
 return p
def extract(archive,dest):
 assert not dest.exists() and not dest.is_symlink();dest.mkdir(mode=0o700);count=total=0;seen=set();links=[]
 with tarfile.open(archive,'r:gz') as t:
  for m in t:
   count+=1
   if count>512:raise ValueError('archive members')
   # Permit an inert root directory entry only.
   if m.isdir() and m.name in ('.','./'):continue
   n=rel(m.name)
   if n in seen:raise ValueError('duplicate tar member')
   seen.add(n);q=dest.joinpath(*n.parts)
   if m.isdir():q.mkdir(parents=True,exist_ok=True);continue
   q.parent.mkdir(parents=True,exist_ok=True);assert not q.exists() and not q.is_symlink()
   if m.issym():
    target=rel(m.linkname);links.append((q,target));continue
   if not m.isfile() or not 0<=m.size<=128*1024**2:raise ValueError('archive type/size')
   total+=m.size
   if total>512*1024**2:raise ValueError('archive expansion')
   with t.extractfile(m) as src,q.open('xb') as out:
    remain=m.size
    while remain:
     x=src.read(min(remain,1024*1024))
     if not x:raise ValueError('short archive member')
     out.write(x);remain-=len(x)
    assert src.read(1)==b''
   q.chmod(0o700 if m.mode&0o111 else 0o600)
 # No symlink parent created during extraction. Only same tree relative targets.
 for q,target in links:
  candidate=q.parent.joinpath(*target.parts);assert candidate.is_relative_to(dest)
  q.symlink_to(target.as_posix())
 for q,target in links:
  resolved=q.resolve(strict=True);assert resolved.is_relative_to(dest) and resolved.is_file() and not resolved.is_symlink()
 return count,total
def runtime_env(server):
 d=server.parent.resolve(strict=True);assert d.is_relative_to(ROOT/'runtime')
 return {'PATH':'/usr/bin:/bin','HOME':str(ROOT),'TMPDIR':str(ROOT),'LC_ALL':'C.UTF-8','LD_LIBRARY_PATH':str(d),'PYTHONDONTWRITEBYTECODE':'1','OMP_NUM_THREADS':'4','CUDA_VISIBLE_DEVICES':'','HIP_VISIBLE_DEVICES':'','ROCR_VISIBLE_DEVICES':''}
def trusted_server():
 root=ROOT/'runtime';assert root.resolve(strict=True)==root and not root.is_symlink()
 candidates=[p for p in root.rglob('llama-server') if p.is_file() and os.access(p,os.X_OK)]
 assert len(candidates)==1;p=candidates[0];resolved=p.resolve(strict=True);assert resolved.is_relative_to(root) and stat.S_ISREG(resolved.stat().st_mode)
 with resolved.open('rb') as f:h=f.read(64)
 assert h[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<H',h,18)[0]==62
 return p
def check_runtime():
 assert not (ROOT/MODEL).exists() and not (ROOT/'runtime-preflight.json').exists()
 archive=pin('runtime');print('BOB079_RUNTIME_STAGE archive_exact',flush=True);num,total=extract(archive,ROOT/'runtime');server=trusted_server();env=runtime_env(server);print('BOB079_RUNTIME_STAGE safe_extract_elf_x64',flush=True)
 # Actual publisher binary identity, flags and loader closure, before any model acquisition.
 def call(args):
  r=subprocess.run(args,env=env,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=40,check=True)
  assert len(r.stdout)<=512*1024;return r.stdout
 version=call([str(server),'--version']);from api_contract import version_build
 build_info=version_build(version);print('BOB079_RUNTIME_STAGE exact_build_version',flush=True)
 help=call([str(server),'--help']);flags=['--host','--model','--ctx-size','--threads','--threads-batch','--parallel','--device','--n-gpu-layers','--no-context-shift','--cache-ram','--no-cache-prompt','--no-webui','--no-ui-mcp-proxy','--no-cache-idle-slots','--jinja','--no-slots','--reasoning','--reasoning-budget','--chat-template-kwargs','--alias','--seed','--temperature','--batch-size','--ubatch-size']
 assert all(x.encode() in help for x in flags);print('BOB079_RUNTIME_STAGE exact_required_flags',flush=True)
 # System loader invoked solely on verified exact archive binary in strict offline namespace.
 ldd=call(['/usr/bin/ldd',str(server)]);assert b'not found' not in ldd and b'statically linked' not in ldd
 dependencies={}
 for line in ldd.decode('utf-8','strict').splitlines():
  if 'linux-vdso.so' in line:continue
  match=re.search(r'(/[^\s]+)\s+\(0x[0-9a-f]+\)',line)
  if not match:raise ValueError('loader dependency format')
  p=pathlib.Path(match.group(1)).resolve(strict=True);st=p.stat();assert p.is_file() and stat.S_ISREG(st.st_mode)
  assert p.is_relative_to(ROOT/'runtime') or (str(p).startswith('/usr/lib/') and st.st_uid==0 and not st.st_mode&0o022)
  assert not re.search(r'cuda|cudart|vulkan|opencl|rocm|hipblas',p.name,re.I)
  dependencies[p.name]={'bytes':st.st_size,'sha256':sha(p),'archive_owned':p.is_relative_to(ROOT/'runtime')}
 members={}
 for p in sorted((ROOT/'runtime').rglob('*')):
  if p.is_symlink():members[p.relative_to(ROOT/'runtime').as_posix()]={'link':os.readlink(p),'sha256':sha(p.resolve(strict=True))}
  elif p.is_file():members[p.relative_to(ROOT/'runtime').as_posix()]={'bytes':p.stat().st_size,'sha256':sha(p)}
 assert members and len(members)<=512
 receipt={'status':'PASS_EXACT_OFFLINE_RUNTIME','archive_sha256':PINS['runtime'][2],'build':'b13368','build_info':build_info,'commit':'7b923e60af99239b876f33c192b736623ab573cf','server':server.relative_to(ROOT/'runtime').as_posix(),'server_sha256':sha(server.resolve()),'members':members,'archive_members':num,'expanded_bytes':total,'version_sha256':hashlib.sha256(version).hexdigest(),'help_sha256':hashlib.sha256(help).hexdigest(),'loader_sha256':hashlib.sha256(ldd).hexdigest(),'dependencies':dependencies,'no_model':True,'exact_flags_verified':flags}
 (ROOT/'runtime-preflight.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print('PASS exact b13368 runtime ELF/version/flags and loader closure; model absent',flush=True)
def recheck_runtime():
 x=json.loads((ROOT/'runtime-preflight.json').read_bytes());assert x['status']=='PASS_EXACT_OFFLINE_RUNTIME' and x['archive_sha256']==PINS['runtime'][2];from api_contract import build_ok;assert build_ok(x['build_info']);pin('runtime');s=trusted_server();assert s.relative_to(ROOT/'runtime').as_posix()==x['server'] and sha(s.resolve())==x['server_sha256']
 actual={}
 for p in sorted((ROOT/'runtime').rglob('*')):
  if p.is_symlink():actual[p.relative_to(ROOT/'runtime').as_posix()]={'link':os.readlink(p),'sha256':sha(p.resolve(strict=True))}
  elif p.is_file():actual[p.relative_to(ROOT/'runtime').as_posix()]={'bytes':p.stat().st_size,'sha256':sha(p)}
 assert actual==x['members'];return s
def isolated(parent_net,uid):
 sys.path.insert(0,str(ROOT));from namespace_preflight import namespace
 namespace(parent_net,uid)
def selftest():
 assert cpus('0-3,5')=={0,1,2,3,5}
 for bad in ['0-2,2','4-1','1,','-1','0-999999','0-1\n']:
  try:cpus(bad)
  except ValueError:pass
  else:raise AssertionError(bad)
 for bad in ['http://huggingface.co/x','https://huggingface.co.evil/x','https://x@huggingface.co/x','https://huggingface.co:81/x']:
  try:check_url(bad,PINS['model'][4])
  except ValueError:pass
  else:raise AssertionError(bad)
 for bad in ('../escape','/root','a/../b','a//b','a\\b','a/./b','C:/x'):
  try:rel(bad)
  except ValueError:pass
  else:raise AssertionError(bad)
 assert rel('./folder/llama-server').as_posix()=='folder/llama-server'
 print('PASS CPU/URL/archive lexical mutation controls; no network or model')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['preflight','fetch-runtime','fetch-model','isolated','runtime-offline','selftest']);p.add_argument('--parent-net');p.add_argument('--uid',type=int);a=p.parse_args()
 if a.mode=='preflight':preflight()
 elif a.mode=='fetch-runtime':fetch('runtime')
 elif a.mode=='fetch-model':fetch('model')
 elif a.mode=='isolated':isolated(a.parent_net,a.uid)
 elif a.mode=='runtime-offline':isolated(a.parent_net,a.uid);check_runtime()
 else:selftest()
