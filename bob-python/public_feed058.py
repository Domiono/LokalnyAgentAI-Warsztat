"""Public RSS/Atom channel metadata; never downloads article text or enclosures."""
import re,time,xml.etree.ElementTree as ET
from urllib.parse import urljoin
from email.utils import parsedate_to_datetime
from datetime import datetime
import public_web
CAP=512*1024;CACHE={};ATOM="{http://www.w3.org/2005/Atom}"
MIME={"application/rss+xml","application/atom+xml","application/xml","text/xml"}
def request(text):
 m=re.fullmatch(r'(?iu)(?:przeczytaj|odczytaj|sprawdź|sprawdz|pokaż|pokaz)\s+(?:kanał\s+|kanal\s+)?(?:RSS|Atom)(?:\s+z)?\s+(https://[^\s<>\x22\x27]+)',text.strip())
 return m[1] if m else None
def plain(value,maxlen):
 return public_web.clean(re.sub(r'<[^>]{0,2000}>',' ',value or ''),maxlen)
def date(value):
 if not isinstance(value,str) or len(value)>80:return ''
 try:
  d=datetime.fromisoformat(value.replace('Z','+00:00')) if re.fullmatch(r'\d{4}-\d{2}-\d{2}T[^\s]{1,60}',value) else parsedate_to_datetime(value)
  if d.tzinfo is None or not 1900<=d.year<=2100:return ''
  return d.isoformat(timespec='seconds')
 except (ValueError,TypeError,AttributeError,OverflowError):return ''
def parse(raw,url):
 if not isinstance(raw,bytes) or len(raw)>CAP:raise ValueError('limit')
 text=raw.decode('utf-8-sig','strict')
 if re.search(r'<!\s*(?:DOCTYPE|ENTITY)',text,re.I) or re.search(r'\x00',text):raise ValueError('DTD')
 root=ET.fromstring(text)
 stack=[(root,1)];count=0
 while stack:
  node,depth=stack.pop();count+=1
  if depth>32 or count>20000:raise ValueError('XML limits')
  stack.extend((child,depth+1) for child in node)
 if root.tag=='rss':
  channel=root.find('channel')
  if channel is None:raise ValueError('channel')
  title=plain(channel.findtext('title'),100);entries=channel.findall('item')
  atom=False
 elif root.tag==ATOM+'feed':
  title=plain(root.findtext(ATOM+'title'),100);entries=root.findall(ATOM+'entry');atom=True
 else:raise ValueError('not feed')
 rows=[];seen=set()
 for e in entries[:60]:
  label=plain(e.findtext(ATOM+'title' if atom else 'title'),160)
  if atom:
   target=next((x.get('href') for x in e.findall(ATOM+'link') if x.get('rel','alternate')=='alternate' and x.get('href')),None)
   rawdate=e.findtext(ATOM+'published') or e.findtext(ATOM+'updated')
  else:target=e.findtext('link');rawdate=e.findtext('pubDate')
  if not label or not isinstance(target,str) or len(target)>600:continue
  try:
   link=urljoin(url,target.strip());public_web.validate(link)
  except (ValueError,TypeError):continue
  if link in seen:continue
  seen.add(link);d=date(rawdate)
  rows.append({'url':link,'label':label,'snippet':('Data zadeklarowana w kanale: '+d+'. ' if d else 'Brak potwierdzonej daty. ')+'Tylko metadane; nie odczytałem artykułu.'})
  if len(rows)>=5:break
 if not rows:raise ValueError('no entries')
 return {'query':url,'links':rows,'provider':('Atom' if atom else 'RSS')+' — publiczny kanał '+(title or 'bez tytułu')+' (kolejność kanału, do 5 pozycji)','scope':'feed'}
def fetch(address):
 host,_=public_web.validate(address);origin=host.removeprefix('www.');now=time.monotonic();prior=CACHE.get(address)
 if prior and now-prior[0]<60:return {**prior[1],'provider':prior[1]['provider']+' (zapisany odczyt, bez ponownego łączenia)'}
 url=address;deadline=now+25
 for _ in range(3):
  h,path=public_web.validate(url)
  if h.removeprefix('www.')!=origin:raise ValueError('redirect')
  left=deadline-time.monotonic()
  if left<=0:raise TimeoutError('feed')
  public_web.check_cooldown(h);conn=public_web.PinnedHTTPS(h,public_web.pinned_ip(h),min(10,left))
  try:
   conn.request('GET',path,headers={'Accept':'application/rss+xml,application/atom+xml,application/xml,text/xml','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.58 public feed reader'})
   r=conn.getresponse()
   if r.status in (301,302,303,307,308):
    loc=r.getheader('Location')
    if not loc:raise ValueError('redirect')
    url=urljoin(url,loc);continue
   if r.status==429:public_web.record_rate_limit(h,r.getheader('Retry-After'))
   if r.status!=200 or r.getheader('Content-Type','').split(';')[0].strip().lower() not in MIME or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
   result=parse(r.read(CAP+1),url)
   if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
   CACHE[address]=(time.monotonic(),result);return result
  finally:conn.close()
 raise ValueError('redirect')
