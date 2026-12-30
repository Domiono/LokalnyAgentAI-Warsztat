"""Public GitHub detected license metadata and source link; never imports code."""
import json,re,time
import public_web
from github_issues056 import REPO,HOST,CAP
CACHE={}
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:licencję|licencje|licencja)\s+(?:w\s+)?repozytorium\s+'+REPO+r'[?!]?',text.strip())
 return m[1] if m else None
def repo_check(repo):
 if not re.fullmatch(REPO,repo) or '..' in repo or re.search(r'(?i)secret|credential|password|token|private[_-]?key',repo):raise ValueError('repository')
 return repo
def parse(raw,repo):
 if len(raw)>CAP:raise ValueError('limit')
 r=json.loads(raw);license=r.get('license');url=r.get('html_url');name=r.get('path')
 if not isinstance(license,dict) or not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,120}',name) or r.get('type')!='file':raise ValueError('license')
 spdx=license.get('spdx_id')
 if not isinstance(spdx,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.+-]{0,80}',spdx):raise ValueError('license')
 host,path=public_web.validate(url)
 if host!='github.com' or not path.lower().startswith(('/'+repo+'/blob/').lower()) or not path.endswith('/'+name):raise ValueError('license link')
 label='Licencja: '+('nierozpoznana (NOASSERTION)' if spdx=='NOASSERTION' else spdx)
 return {'query':repo,'links':[{'label':label,'url':url,'snippet':'Identyfikator wykryty przez GitHub dla tego pliku. To nie jest weryfikacja praw do wszystkich zasobów ani zgodności zastosowania. Nie importowałem kodu.'}],'provider':'GitHub — metadane licencji publicznego repozytorium','scope':'license'}
def run(repo):
 repo_check(repo);key=repo.lower();now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:return {**prior[1],'provider':prior[1]['provider']+' (zapisany odczyt, bez ponownego łączenia)'}
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/repos/'+repo+'/license',headers={'Accept':'application/vnd.github+json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.57 public license metadata'})
  r=conn.getresponse()
  if r.status==429 or r.status==403 and r.getheader('X-RateLimit-Remaining')=='0':public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  result=parse(r.read(CAP+1),repo)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[key]=(time.monotonic(),result);return result
 finally:conn.close()
