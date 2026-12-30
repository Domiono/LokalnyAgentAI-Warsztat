"""Public exact npm package/tag metadata; no package download or installation."""
import json,re,time
from urllib.parse import quote
import public_web
HOST='registry.npmjs.org';CAP=512*1024;CACHE={}
NAME=r'(?:@[a-z0-9][a-z0-9._-]{0,39}/)?[a-z0-9][a-z0-9._-]{0,79}'
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:zależności\s+pakietu|zaleznosci\s+pakietu|paczkę|paczke|bibliotekę|biblioteke|pakiet(?=\s+@))\s+('+NAME+r')\s+w\s+npm[?!]?',text.strip())
 return m[1] if m else None
def check(name):
 if not re.fullmatch(NAME,name) or '..' in name or re.search(r'(?i)secret|credential|password|token|private[_-]?key',name):raise ValueError('package')
 return name
def parse(raw,name):
 key=check(name)
 if len(raw)>CAP:raise ValueError('limit')
 d=json.loads(raw)
 if not isinstance(d,dict) or d.get('name')!=key:raise ValueError('metadata')
 version=d.get('version')
 if not isinstance(version,str) or not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?(?:\+[A-Za-z0-9.-]+)?',version) or len(version)>80:raise ValueError('version')
 engines=d.get('engines',{})
 if not isinstance(engines,dict):raise ValueError('engines')
 req=engines.get('node')
 if req is None or req=='':req='nie podano'
 elif not isinstance(req,str) or not re.fullmatch(r'[0-9A-Za-z .<>=!~,*+()_^|xX-]{1,120}',req):raise ValueError('node')
 counts=[]
 for k in ('dependencies','peerDependencies','optionalDependencies'):
  x=d.get(k,{})
  if not isinstance(x,dict) or len(x)>1000:raise ValueError('dependencies')
  counts.append(len(x))
 dep=d.get('deprecated')
 if dep is not None and not isinstance(dep,str):raise ValueError('deprecated')
 note='oznaczone jako przestarzałe' if dep else 'brak deklaracji deprecated'
 detail=f'Wersja z tagu latest: {version}; wymagany Node.js: {req}; zależności: {counts[0]}, peer: {counts[1]}, opcjonalne: {counts[2]}; {note}. Metadane wydawcy, nie ocena bezpieczeństwa ani zgodności urządzenia. Nie pobieram ani nie instaluję paczki.'
 return {'query':key,'links':[{'label':'Pakiet '+key,'url':'https://'+HOST+'/'+quote(key,safe='')+'/latest','snippet':detail}],'provider':'npm — publiczne metadane tagu latest','scope':'npm'}
def run(name):
 key=check(name);now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:return {**prior[1],'provider':prior[1]['provider']+' (zapisany odczyt, bez ponownego łączenia)'}
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/'+quote(key,safe='')+'/latest',headers={'Accept':'application/json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.59 public npm metadata'})
  r=conn.getresponse()
  if r.status==429:public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  out=parse(r.read(CAP+1),name)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[key]=(time.monotonic(),out);return out
 finally:conn.close()
