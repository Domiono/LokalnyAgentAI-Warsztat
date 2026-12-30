"""Read-only public PyPI release metadata. No downloads, installs, or dependency execution."""
import json,re,time
import public_web
HOST='pypi.org';CAP=512*1024;CACHE={}
NAME=r'[A-Za-z0-9][A-Za-z0-9._-]{0,79}'
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:dystrybucje\s+pakietu|pliki\s+pakietu|paczkę|paczke|bibliotekę|biblioteke)\s+('+NAME+r')\s+w\s+PyPI[?!]?',text.strip())
 return m[1] if m else None
def check(name):
 if not re.fullmatch(NAME,name) or '..' in name or re.search(r'(?i)secret|credential|password|token|private[_-]?key',name):raise ValueError('package')
 return re.sub(r'[-_.]+','-',name).lower()
def parse(raw,name):
 key=check(name)
 if len(raw)>CAP:raise ValueError('limit')
 d=json.loads(raw)
 if not isinstance(d,dict) or not isinstance(d.get('info'),dict):raise ValueError('response')
 info=d['info'];n=info.get('name');version=info.get('version');req=info.get('requires_python')
 if not isinstance(n,str) or check(n)!=key or not isinstance(version,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._+!-]{0,79}',version):raise ValueError('metadata')
 if req is None or req=='':req='nie podano'
 elif not isinstance(req,str) or not re.fullmatch(r'[0-9A-Za-z .<>=!~,*+()_-]{1,120}',req):raise ValueError('requires')
 urls=d.get('urls')
 if not isinstance(urls,list) or len(urls)>300:raise ValueError('files')
 wheels=sdist=yanked=unknown=0
 for u in urls:
  if not isinstance(u,dict) or type(u.get('yanked'))!=bool:unknown+=1;continue
  if u['yanked']:yanked+=1;continue
  if u.get('packagetype')=='bdist_wheel':wheels+=1
  elif u.get('packagetype')=='sdist':sdist+=1
  else:unknown+=1
 detail=f'Wersja według PyPI: {version}; wymagany Python: {req}; aktywne pliki wheel: {wheels}; archiwa źródłowe: {sdist}; wycofane: {yanked}; inne lub niepotwierdzone: {unknown}. Metadane wydawcy, nie ocena bezpieczeństwa ani zgodności urządzenia. Niczego nie instaluję ani nie pobieram paczki.'
 return {'query':key,'links':[{'label':'Pakiet '+n,'url':'https://pypi.org/project/'+key+'/','snippet':detail}],'provider':'PyPI — metadane publicznego wydania','scope':'pypi'}
def run(name):
 key=check(name);now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:return {**prior[1],'provider':prior[1]['provider']+' (zapisany odczyt, bez ponownego łączenia)'}
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/pypi/'+key+'/json',headers={'Accept':'application/json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.59 public PyPI metadata'})
  r=conn.getresponse()
  if r.status==429:public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  out=parse(r.read(CAP+1),name)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[key]=(time.monotonic(),out);return out
 finally:conn.close()
