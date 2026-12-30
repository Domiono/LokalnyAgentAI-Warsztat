"""Public Crossref bibliographic metadata search, never reads full papers.
Official API: https://www.crossref.org/documentation/retrieve-metadata/rest-api/
"""
import json,re,time
from urllib.parse import urlencode
import public_web
HOST="api.crossref.org";CAP=256*1024;CACHE={}
def request(text):
 m=re.fullmatch(r'(?iu)(?:znajdź|znajdz|wyszukaj|poszukaj|szukaj)\s+(?:mi\s+)?(?:publikacje|artykuły|artykuly)\s+naukowe\s+(?:o\s+|na\s+temat\s+)?(.{2,300})',text.strip())
 return m[1].strip() if m else None
def parse(raw,q):
 if len(raw)>CAP:raise ValueError('limit')
 d=json.loads(raw);m=d.get('message')
 if d.get('status')!='ok' or not isinstance(m,dict) or not isinstance(m.get('items'),list):raise ValueError('format')
 rows=[];seen=set()
 for r in m['items'][:5]:
  if not isinstance(r,dict):continue
  doi=r.get('DOI');title=r.get('title')
  if not isinstance(doi,str) or not re.fullmatch(r'10\.\d{4,9}/[A-Za-z0-9._/-]{1,180}',doi) or not isinstance(title,list) or not title or not isinstance(title[0],str):continue
  url='https://doi.org/'+doi
  try:public_web.validate(url)
  except ValueError:continue
  label=public_web.clean(title[0],160);key=doi.lower()
  if not label or key in seen:continue
  seen.add(key);year=None;published=r.get('published')
  if isinstance(published,dict):
   dp=published.get('date-parts')
   if isinstance(dp,list) and dp and isinstance(dp[0],list) and dp[0] and type(dp[0][0]) is int and 1000<=dp[0][0]<=2100:year=dp[0][0]
  source=r.get('container-title');journal=public_web.clean(source[0],100) if isinstance(source,list) and source and isinstance(source[0],str) else ''
  desc=('Rok '+str(year)+'. ' if year else '')+('Źródło: '+journal+'. ' if journal else '')+'Metadane publikacji, nie zweryfikowane ustalenia.'
  rows.append({'url':url,'label':label,'snippet':desc})
 if not rows:raise ValueError('no results')
 return {'query':q,'links':rows,'provider':'Crossref — publiczne metadane publikacji (bez pełnej treści)','scope':'crossref'}
def search(query):
 from web_search import check_query
 q=check_query(query);k=q.lower();now=time.monotonic();prior=CACHE.get(k)
 if prior and now-prior[0]<60:return {**prior[1],'provider':prior[1]['provider']+' (zapisany odczyt, bez ponownego łączenia)'}
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/works?'+urlencode({'query.bibliographic':q,'rows':5,'select':'DOI,title,published,container-title'}),headers={'Accept':'application/json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.57 public bibliographic search'})
  r=conn.getresponse()
  if r.status==429:public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  result=parse(r.read(CAP+1),q)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[k]=(time.monotonic(),result);return result
 finally:conn.close()
