"""Public recent commit metadata; no clone, diff, private repo, or code execution."""
import json,re,time
from urllib.parse import urlencode
import public_web
from github_issues056 import REPO,HOST,CAP
from github_license057 import repo_check
from project_read import scrub
CACHE={}
BRANCH=r"[A-Za-z0-9][A-Za-z0-9_./-]{0,80}"
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:ostatnie\s+)?(?:commity|zmiany)\s+(?:w\s+)?repozytorium\s+'+REPO+r'(?:\s+(?:na\s+)?(?:gałęzi|galezi)\s+('+BRANCH+r'))?[?!]?',text.strip())
 return (m[1],m[2] or '') if m else None
def check(repo,branch):
 repo_check(repo)
 if branch and (not re.fullmatch(BRANCH,branch) or '..' in branch or branch.endswith('/') or '//' in branch or re.search(r'(?i)secret|credential|password|token|private[_-]?key',branch)):raise ValueError('branch')
def parse(raw,repo,branch):
 if len(raw)>CAP:raise ValueError('limit')
 data=json.loads(raw)
 if not isinstance(data,list) or len(data)>5:raise ValueError('records')
 rows=[];seen=set()
 for r in data:
  try:
   sha=r['sha'];url=r['html_url'];commit=r['commit'];date=commit['committer']['date'];title=commit['message'].splitlines()[0]
   if not re.fullmatch(r'[0-9a-f]{40}',sha) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',date):continue
   host,path=public_web.validate(url)
   if host!='github.com' or path.lower()!=('/'+repo+'/commit/'+sha).lower() or sha in seen:continue
   seen.add(sha)
   title=public_web.clean(scrub(title),120)
   if not title:continue
   rows.append({'label':sha[:8]+' — '+title,'url':url,'snippet':'Data committera: '+date+'. Tylko publiczny opis commitu, nie zawartość kodu.'})
  except (KeyError,AttributeError,IndexError,TypeError,ValueError):continue
 if not rows:raise ValueError('no confirmed commits')
 return {'query':repo+(' — '+branch if branch else ' — domyślna gałąź'),'links':rows,'provider':'GitHub — ostatnie publiczne commity (maks. 5)','scope':'commits'}
def run(repo,branch=""):
 check(repo,branch);key=(repo.lower(),branch);now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:return {**prior[1],'provider':prior[1]['provider']+' (zapisany odczyt, bez ponownego łączenia)'}
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/repos/'+repo+'/commits?'+urlencode({'per_page':5,**({'sha':branch} if branch else {})}),headers={'Accept':'application/vnd.github+json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.57 public commit metadata'})
  r=conn.getresponse()
  if r.status==429 or r.status==403 and r.getheader('X-RateLimit-Remaining')=='0':public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  result=parse(r.read(CAP+1),repo,branch)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[key]=(time.monotonic(),result);return result
 finally:conn.close()
