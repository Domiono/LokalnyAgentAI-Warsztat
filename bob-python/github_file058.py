"""Explicit public GitHub text range; validated blob hash, no execution/import."""
import base64,hashlib,json,re,time
import public_web,project_read
from github_license057 import repo_check
from github_issues056 import REPO,HOST,CAP
from github_tree058 import PATH,safe
CACHE={};MAX=128*1024
EXT={'.gd','.gdshader','.cs','.cpp','.c','.h','.hpp','.py','.java','.kt','.js','.ts','.json','.md','.txt','.toml','.yml','.yaml','.xml','.tscn','.tres','.godot','.rs','.go','.html','.css','.sh','.ps1'}
def request(text):
 m=re.fullmatch(r'(?iu)(?:pokaż|pokaz|odczytaj)\s+kod\s+z\s+repozytorium\s+'+REPO+r'\s+plik\s+('+PATH+r')\s+wiersze\s+(\d{1,6})\s*(?:-|–|do)\s*(\d{1,6})[?!]?',text.strip())
 return (m[1],m[2],int(m[3]),int(m[4])) if m else None
def check(repo,path,start,end):
 repo_check(repo)
 if not safe(path) or '.'+path.rsplit('.',1)[-1].lower() not in EXT or not 1<=start<=end or end-start>=20:raise ValueError('path or range')
def parse_detail(raw,repo,path,start,end,expected=None):
 if len(raw)>CAP:raise ValueError('response size')
 r=json.loads(raw);size=r.get('size');sha=r.get('sha');encoded=r.get('content');url=r.get('html_url')
 if r.get('type')!='file' or r.get('path')!=path or r.get('encoding')!='base64' or r.get('submodule_git_url') or r.get('target') or type(size) is not int or not 0<=size<=MAX or not isinstance(sha,str) or not re.fullmatch('[a-f0-9]{40}',sha) or not isinstance(encoded,str):raise ValueError('metadata')
 h,p=public_web.validate(url)
 if h!='github.com' or not p.lower().startswith(('/'+repo+'/blob/').lower()) or not p.endswith('/'+path):raise ValueError('link')
 b=base64.b64decode(encoded.replace('\n','').replace('\r',''),validate=True)
 if len(b)!=size or hashlib.sha1(f'blob {size}\0'.encode('ascii')+b).hexdigest()!=sha:raise ValueError('blob mismatch')
 if expected is not None and sha!=expected:raise ValueError('blob changed')
 content=b.decode('utf-8-sig','strict')
 if any(ord(x)<32 and x not in '\n\r\t' or ord(x)==127 for x in content) or '-----BEGIN ' in content and 'PRIVATE KEY-----' in content:raise ValueError('binary or private key')
 lines=re.split(r'\r\n|\n|\r',content);lines=lines[:-1] if content.endswith(('\n','\r')) else lines
 if not content:lines=[]
 prefix=f'Publiczny odczyt kodu {repo}/{path}, blob {sha[:12]}, bez zmian.\nŹródło: {url}'
 anchor={'kind':'project_read','scope':'public_file058','repo':repo,'path':path,'sha':sha,'width':end-start+1,'last':min(start-1,len(lines)),'total':len(lines)}
 if start>len(lines):return prefix+f'\nPlik ma {len(lines)} wierszy; wskazany początek nie istnieje.',anchor
 out=[prefix];limited=end>len(lines)
 for i in range(start-1,min(end,len(lines))):
  row=project_read.scrub(lines[i]);limited|=len(row)>180;shown=f'{i+1}: {row[:180]}'
  if sum(map(len,out))+len(shown)>2700:limited=True;break
  out.append(shown);anchor['last']=i+1
 if limited:out.append('Odczyt skrócony do istniejących wierszy i limitu tekstu.')
 return '\n'.join(out),anchor
def parse(raw,repo,path,start,end):return parse_detail(raw,repo,path,start,end)[0]
def run_detail(repo,path,start,end,expected=None):
 check(repo,path,start,end);key=(repo.lower(),path,start,end);now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:
  answer,anchor=prior[1]
  if expected is not None and anchor['sha']!=expected:raise ValueError('blob changed')
  return answer+'\nZapisany odczyt, bez ponownego łączenia.',dict(anchor)
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/repos/'+repo+'/contents/'+path,headers={'Accept':'application/vnd.github+json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.58 public file range'})
  r=conn.getresponse()
  if r.status==429 or r.status==403 and r.getheader('X-RateLimit-Remaining')=='0':public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  answer=parse_detail(r.read(CAP+1),repo,path,start,end,expected)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[key]=(time.monotonic(),answer);return answer
 finally:conn.close()

def run(repo,path,start,end):return run_detail(repo,path,start,end)[0]

def next_requested(text):
 from natural_chat import fold
 return fold(text).rstrip(' ?!.') in ('kolejne wiersze','pokaz kolejne wiersze','odczytaj kolejne wiersze','pokaz nastepne wiersze','nastepne wiersze')
def next_range(a):
 if not isinstance(a,dict) or a.get('kind')!='project_read' or a.get('scope')!='public_file058':return None
 try:
  repo,path,sha,width,last,total=(a[k] for k in ('repo','path','sha','width','last','total'))
  if not isinstance(sha,str) or not re.fullmatch('[a-f0-9]{40}',sha) or any(type(x) is not int for x in (width,last,total)) or not 1<=width<=20 or not 0<=last<=total<=MAX: return None
  start=last+1;end=min(total,last+width)
  if start>end:return ()
  check(repo,path,start,end);return repo,path,start,end,sha
 except (KeyError,ValueError,TypeError):return None
