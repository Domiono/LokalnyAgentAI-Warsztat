"""Inert QA-only publisher-pinned acquisition and runner preflight. Never logs redirect URLs."""
import argparse,hashlib,json,os,pathlib,platform,re,shutil,stat,sys,urllib.request,urllib.parse
ROOT=pathlib.Path(__file__).resolve().parent
P=ROOT/'model-research-gemma4-HOLD'
WHEEL=P/'runtime-metadata/litert_lm_api-0.21.0-py3-none-manylinux_2_27_x86_64.whl'
MODEL=P/'model-private/gemma-4-E2B-it.litertlm'
PINS=((WHEEL,31594965,'abd1741a9236016f6d43d0ee64a5bc9e40752181021a314eaac48e2879656709','https://files.pythonhosted.org/packages/b8/47/c273b02d2f0bd97fc90707d18ed99918ade660f8d5d5a7a7142a25c6c223/litert_lm_api-0.21.0-py3-none-manylinux_2_27_x86_64.whl',{'files.pythonhosted.org'}),(MODEL,2588147712,'181938105e0eefd105961417e8da75903eacda102c4fce9ce90f50b97139a63c','https://huggingface.co/litert-community/gemma-4-E2B-it-litert-lm/resolve/6e5c4f1e395deb959c494953478fa5cec4b8008f/gemma-4-E2B-it.litertlm',{'huggingface.co','us.aws.cdn.hf.co'}))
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
 lib,version=platform.libc_ver(); assert lib=='glibc' and tuple(map(int,version.split('.')[:2]))>=(2,27)
 cpu={k:cpus(pathlib.Path('/sys/devices/system/cpu',k).read_text().strip()) for k in ('online','possible','present')}
 affinity=os.sched_getaffinity(0);assert cpu['online']<=cpu['present']<=cpu['possible'] and len(affinity)>=4 and affinity<=cpu['online']
 assert pathlib.Path('/proc/cpuinfo').stat().st_mode
 assert shutil.disk_usage(ROOT).free>6*1024**3
 print(json.dumps({'preflight':'PASS regular Linux sysfs','glibc':version,'online':len(cpu['online']),'present':len(cpu['present']),'possible':len(cpu['possible']),'affinity':len(affinity),'python':platform.python_version(),'disk_free':shutil.disk_usage(ROOT).free}))

def check_url(url,hosts):
 u=urllib.parse.urlsplit(url)
 if u.scheme!='https' or u.hostname not in hosts or u.username or u.password or u.port not in (None,443):raise ValueError('unapproved redirect host')
class Redirect(urllib.request.HTTPRedirectHandler):
 def __init__(self,hosts):self.hosts=hosts;self.count=0
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.count+=1
  if self.count>3:raise ValueError('redirect count')
  check_url(newurl,self.hosts)
  return super().redirect_request(req,fp,code,msg,headers,newurl)

def fetch():
 preflight()
 (P/'model-private').mkdir(mode=0o700)
 for dest,size,sha,url,hosts in PINS:
  check_url(url,hosts); assert not dest.exists() and not dest.is_symlink()
  redirect=Redirect(hosts); opener=urllib.request.build_opener(redirect)
  n=0;h=hashlib.sha256(); fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  try:
   with os.fdopen(fd,'wb') as out, opener.open(urllib.request.Request(url,headers={'Accept-Encoding':'identity','User-Agent':'Bob-offline-synthetic-qa/1'}),timeout=90) as r:
    check_url(r.geturl(),hosts)
    if r.status!=200 or r.headers.get('Content-Encoding','identity')!='identity' or int(r.headers.get('Content-Length','-1'))!=size:raise ValueError('publisher length/status mismatch')
    while True:
     chunk=r.read(1024*1024)
     if not chunk:break
     n+=len(chunk)
     if n>size:raise ValueError('oversized input')
     h.update(chunk);out.write(chunk)
    out.flush();os.fsync(out.fileno())
  except Exception as e:
   dest.unlink(missing_ok=True);raise RuntimeError('HOLD publisher fetch: '+type(e).__name__) from None
  if n!=size or h.hexdigest()!=sha:dest.unlink();raise RuntimeError('HOLD publisher digest/length')
  print(json.dumps({'pin':'PASS','name':dest.name,'bytes':n,'sha256':sha,'redirects':redirect.count}),flush=True)

def isolated(parent_net,uid):
 assert os.getuid()==uid and uid!=0
 assert os.readlink('/proc/self/ns/net')!=parent_net
 status=dict(line.split(':',1) for line in pathlib.Path('/proc/self/status').read_text().splitlines() if ':' in line)
 assert int(status['CapEff'].strip(),16)==0 and status['NoNewPrivs'].strip()=='1'
 interfaces={line.split(':',1)[0].strip() for line in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:]};assert interfaces=={'lo'}
 assert len(pathlib.Path('/proc/net/route').read_text().splitlines())==1
 print('PASS private network namespace, nonroot/no capabilities, only lo, no IPv4 route',flush=True)

def selftest():
 assert cpus('0-3,5')=={0,1,2,3,5}
 for bad in ['0-2,2','4-1','1,','-1','0-999999','0-1\n']:
  try:cpus(bad)
  except ValueError:pass
  else:raise AssertionError(bad)
 for bad in ['http://huggingface.co/x','https://huggingface.co.evil/x','https://x@huggingface.co/x','https://huggingface.co:81/x']:
  try:check_url(bad,{'huggingface.co'})
  except ValueError:pass
  else:raise AssertionError(bad)
 print('PASS CPU metadata and publisher URL guard synthetic tests; no network')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['preflight','fetch','isolated','selftest']);p.add_argument('--parent-net');p.add_argument('--uid',type=int);a=p.parse_args()
 if a.mode=='preflight':preflight()
 elif a.mode=='fetch':fetch()
 elif a.mode=='isolated':isolated(a.parent_net,a.uid)
 else:selftest()
