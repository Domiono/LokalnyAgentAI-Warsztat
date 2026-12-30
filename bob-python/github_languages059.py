"""Public GitHub detected language byte counts, never downloads or executes source."""
import json,re,time
import public_web
from github_issues056 import REPO,HOST,CAP
from github_license057 import repo_check
CACHE={}
def request(text):
 m=re.fullmatch(r'(?iu)(?:(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:języki|jezyki)(?:\s+programowania)?\s+(?:w\s+)?repozytorium|z\s+jakich\s+języków\s+korzysta\s+repozytorium|z\s+jakich\s+jezykow\s+korzysta\s+repozytorium)\s+'+REPO+r'[?!]?',text.strip())
 return m[1] if m else None
def parse(raw,repo):
 repo_check(repo)
 if len(raw)>CAP:raise ValueError('limit')
 r=json.loads(raw)
 if not isinstance(r,dict) or not r or len(r)>100:raise ValueError('languages')
 rows=[]
 for name,num in r.items():
  if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 .#+_()/-]{0,59}',name) or type(num)!=int or not 0<num<=10**12:raise ValueError('language')
  rows.append((name,num))
 total=sum(n for _,n in rows)
 rows.sort(key=lambda i:(-i[1],i[0].lower(),i[0]))
 detail='; '.join(f'{name}: {n} B ({(n*1000+total//2)//total/10:.1f}%)' for name,n in rows[:8])
 if len(rows)>8:detail+=f'; pozostałych języków: {len(rows)-8}'
 return {'query':repo,'links':[{'label':'Języki według GitHub', 'url':'https://github.com/'+repo, 'snippet':detail+f'. Łącznie {total} B kodu klasyfikowanego przez GitHub; nie liczba linii, nie ocena jakości. Nie pobierałem kodu.'}],'provider':'GitHub — statystyka języków publicznego repozytorium','scope':'languages'}
def run(repo):
 repo_check(repo);key=repo.lower();now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:return {**prior[1],'provider':prior[1]['provider']+' (zapisany odczyt, bez ponownego łączenia)'}
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/repos/'+repo+'/languages',headers={'Accept':'application/vnd.github+json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.59 public language metadata'})
  r=conn.getresponse()
  if r.status==429 or r.status==403 and r.getheader('X-RateLimit-Remaining')=='0':public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  result=parse(r.read(CAP+1),repo)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[key]=(time.monotonic(),result);return result
 finally:conn.close()
