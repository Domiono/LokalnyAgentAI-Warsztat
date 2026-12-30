"""Bounded public GitHub revision comparison; never applies a patch or executes repository code."""
import json,re,time
import public_web
from github_issues056 import REPO,HOST,CAP
from github_license057 import repo_check
CACHE={}
SHA=r'([0-9a-f]{40})'
def request(text):
 m=re.fullmatch(r'(?iu)(?:porównaj|porownaj)\s+(?:commity|rewizje)\s+w\s+repozytorium\s+'+REPO+r'\s+'+SHA+r'\s+(?:z\s+)?'+SHA+r'[?!]?',text.strip())
 return tuple(m.groups()) if m else None
def check(repo,base,head):
 repo_check(repo)
 if not all(re.fullmatch(r'[0-9a-fA-F]{40}',x) for x in (base,head)):raise ValueError('revision')
def parse(raw,repo,base,head):
 check(repo,base,head)
 if len(raw)>CAP:raise ValueError('limit')
 r=json.loads(raw)
 if not isinstance(r,dict) or not isinstance(r.get('base_commit'),dict) or r['base_commit'].get('sha','').lower()!=base.lower():raise ValueError('base')
 status=r.get('status');a,b,n=(r.get(k) for k in ('ahead_by','behind_by','total_commits'))
 expected={'identical':(False,False),'ahead':(True,False),'behind':(False,True),'diverged':(True,True)}
 if any(type(x)!=int or not 0<=x<=10**7 for x in (a,b,n)) or status not in expected or expected[status]!=(a>0,b>0):raise ValueError('counts')
 rows=r.get('files')
 if not isinstance(rows,list) or len(rows)>300:raise ValueError('files')
 shown=[]
 for row in rows:
  if len(shown)>=8:break
  if not isinstance(row,dict):continue
  name=row.get('filename');state=row.get('status')
  if state not in ('added','removed','modified','renamed','copied','changed','unchanged') or not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9_. /+-]{1,180}',name) or '..' in name or re.search(r'(?i)secret|credential|password|token|private[_-]?key',name):continue
  shown.append(name+' ('+state+')')
 detail=f'Status: {status}; do przodu: {a}; do tyłu: {b}; commity według API: {n}; pliki zwrócone: {len(rows)} (limit API 300).'
 if shown:detail+=' Wybrane ścieżki: '+'; '.join(shown)+'.'
 detail+=' Nie wyświetlam treści diffów, nie zmieniam repozytorium.'
 return {'query':repo+' '+base.lower()+' → '+head.lower(),'links':[{'label':'Commit końcowy porównania','url':'https://github.com/'+repo+'/commit/'+head.lower(),'snippet':detail}],'provider':'GitHub — porównanie dwóch publicznych rewizji','scope':'compare'}
def run(repo,base,head):
 check(repo,base,head);key=(repo.lower(),base.lower(),head.lower());now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:return {**prior[1],'provider':prior[1]['provider']+' (zapisany odczyt, bez ponownego łączenia)'}
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/repos/'+repo+'/compare/'+base.lower()+'...'+head.lower(),headers={'Accept':'application/vnd.github+json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.59 public revision comparison'})
  r=conn.getresponse()
  if r.status==429 or r.status==403 and r.getheader('X-RateLimit-Remaining')=='0':public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  result=parse(r.read(CAP+1),repo,base,head)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[key]=(time.monotonic(),result);return result
 finally:conn.close()
