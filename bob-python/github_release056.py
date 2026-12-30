"""Public GitHub latest stable release metadata; never downloads assets."""
import json,re,time
import public_web
from github_issues056 import REPO,HOST,CAP
CACHE={}
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:najnowsze\s+wydanie|ostatnie\s+wydanie|najnowszą\s+wersję|najnowsza\s+wersje)\s+(?:w\s+)?repozytorium\s+'+REPO+r'[?!]?',text.strip())
 return m[1] if m else None
def repo_check(repo):
 if not re.fullmatch(REPO,repo) or '..' in repo or re.search(r'(?i)secret|credential|password|token|private[_-]?key',repo):raise ValueError('repository')
 return repo
def parse(raw,repo):
 if len(raw)>CAP:raise ValueError('limit')
 r=json.loads(raw);tag=r.get('tag_name');url=r.get('html_url');date=r.get('published_at')
 if r.get('draft') is not False or r.get('prerelease') is not False or not isinstance(tag,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.+-]{0,100}',tag) or not isinstance(date,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',date):raise ValueError('release')
 host,path=public_web.validate(url)
 if host!='github.com' or path.lower()!=('/'+repo+'/releases/tag/'+tag).lower():raise ValueError('release link')
 assets=r.get('assets')
 if not isinstance(assets,list) or len(assets)>200:raise ValueError('assets')
 return {'query':repo,'links':[{'label':'Wydanie '+tag,'url':url,'snippet':f'Opublikowane {date}; zadeklarowanych plików wydania: {len(assets)}. Nie pobrałem plików ani nie sprawdziłem zgodności.'}],'provider':'GitHub — najnowsze stabilne wydanie według publicznego API','scope':'release'}
def run(repo):
 repo_check(repo);key=repo.lower();now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:return {**prior[1],'provider':prior[1]['provider']+' (zapisany odczyt, bez ponownego łączenia)'}
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/repos/'+repo+'/releases/latest',headers={'Accept':'application/vnd.github+json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.56 public release metadata'})
  r=conn.getresponse()
  if r.status==429 or r.status==403 and r.getheader('X-RateLimit-Remaining')=='0':public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  result=parse(r.read(CAP+1),repo)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[key]=(time.monotonic(),result);return result
 finally:conn.close()
