"""Public Wikimedia Commons file page search, metadata only, no image download."""
import json,re,time
from urllib.parse import quote,urlencode
import public_web,web_search
HOST="commons.wikimedia.org";CAP=512000;CACHE={}
def request(text):
 m=re.fullmatch(r'(?iu)(?:wyszukaj|znajdź|znajdz|szukaj)\s+(?:(?:obrazy|zdjęcia|zdjecia|tekstury)\s+)?w\s+Wikimedia\s+Commons\s+(.{2,160})[?!]?',text.strip())
 return m[1].rstrip('?!').strip() if m else None
def check(q):
 q=web_search.check_query(q)
 if not re.fullmatch(r'[A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż ._-]{2,120}',q) or any(t.upper() in ('OR','AND','NOT') or t.startswith('-') for t in q.split()):raise ValueError('query')
 return q
def parse(raw,q):
 if len(raw)>CAP:raise ValueError('limit')
 d=json.loads(raw);pages=d.get('query',{}).get('pages')
 if not isinstance(pages,list) or len(pages)>8:raise ValueError('response')
 rows=[]
 for page in pages:
  try:
   if not isinstance(page,dict) or page.get('ns')!=6:continue
   title=page['title'];info=page['imageinfo'][0]
   if not isinstance(title,str) or not title.startswith('File:') or not 6<len(title)<=150 or re.search(r'[\x00-\x1f<>]',title):continue
   if info.get('mime') not in ('image/jpeg','image/png','image/webp','image/svg+xml'):continue
   w,h=info.get('width'),info.get('height')
   if type(w)!=int or type(h)!=int or not 1<=w<=100000 or not 1<=h<=100000:continue
   lic=info.get('extmetadata',{}).get('LicenseShortName',{}).get('value')
   lic=lic if isinstance(lic,str) and re.fullmatch(r'[A-Za-z0-9 .()+_-]{1,60}',lic) else 'niepotwierdzona'
   url='https://'+HOST+'/wiki/'+quote(title.replace(' ','_'),safe='')
   public_web.validate(url)
   rows.append((page.get('index',999) if type(page.get('index'))==int else 999,{'label':public_web.clean(title[5:],140),'url':url,'snippet':f'{w} × {h} px; deklarowana licencja: {lic}. Sprawdź stronę pliku i warunki użycia. Nie pobrałem obrazu.'}))
  except (KeyError,TypeError,ValueError,AttributeError,IndexError):continue
 rows.sort(key=lambda i:i[0])
 if not rows:raise ValueError('no verified visual metadata')
 return {'query':q,'links':[r[1] for r in rows[:5]],'provider':'Wikimedia Commons — publiczne metadane obrazów','scope':'commons'}
def run(q):
 q=check(q);now=time.monotonic();prior=CACHE.get(q.lower())
 if prior and now-prior[0]<60:return {**prior[1],'provider':prior[1]['provider']+' (zapisany odczyt, bez ponownego łączenia)'}
 path='/w/api.php?'+urlencode({'action':'query','generator':'search','gsrnamespace':6,'gsrlimit':5,'gsrsearch':q,'prop':'imageinfo','iiprop':'size|mime|extmetadata','iiextmetadatafilter':'LicenseShortName','format':'json','formatversion':2})
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET',path,headers={'Accept':'application/json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.59 public Commons metadata search'})
  r=conn.getresponse()
  if r.status==429:public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  data=parse(r.read(CAP+1),q)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[q.lower()]=(time.monotonic(),data);return data
 finally:conn.close()
