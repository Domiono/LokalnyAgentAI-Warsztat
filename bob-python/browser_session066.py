"""Bounded explicit public text browser; actual page snapshots, no raw HTML.
Session-local history, no new read on back/forward/share. Only current entry
may supply a numbered link or chat transfer; unrelated stale actions held.
"""
from collections import deque
import copy,re,http.client
import public_web,web_search,page_evidence
CAP=12
class Browser066:
 def __init__(self):self.current=None;self.back=deque(maxlen=CAP);self.forward=deque(maxlen=CAP);self.sequence=0
 def view(self,message=None):
  e=self.current
  out={'message':message or ('Odczyt gotowy. Możesz przenieść wynik do rozmowy.' if e else 'Wpisz publiczny adres HTTPS albo hasło do wyszukania.'),'back':bool(self.back),'forward':bool(self.forward),'entry':None}
  if e:out['entry']={k:copy.deepcopy(e[k]) for k in ('id','address','text','links','visual')}
  return out
 def address(self,text):
  if not isinstance(text,str) or not 1<=len(text.strip())<=560 or re.search(r'\s',text.strip()):raise ValueError('Wpisz publiczny adres HTTPS.')
  t=text.strip();url=t if '://' in t else 'https://'+t;public_web.validate(url);return url
 def check_current(self,data):
  if self.current is None or type(data.get('id')) is not int or data['id']!=self.current['id']:raise ValueError('Wybierz bieżący odczyt przeglądarki.')
  return self.current
 def push(self,e):
  self.sequence+=1;e['id']=self.sequence
  if self.current:self.back.append(self.current)
  self.forward.clear();self.current=e
  return self.view()
 def open(self,address):
  url=self.address(address);origin=public_web.validate(url)[0].removeprefix('www.')
  page=public_web.read_url(url);final=page['url'];host=public_web.validate(final)[0].removeprefix('www.')
  if host!=origin:raise ValueError('Niepotwierdzone przekierowanie do innej domeny.')
  anchor=page_evidence.anchor(page,direct=True);links=[]
  for x in anchor['links'][:8]:
   try:
    if public_web.validate(x['url'])[0].removeprefix('www.')==host:links.append({'url':x['url'],'label':public_web.clean(x['label'],160)})
   except (ValueError,TypeError,KeyError):continue
  anchor['links']=links
  return self.push({'address':final,'text':public_web.format_result({**page,'links':links}),'links':links,'visual':final,'anchor':anchor})
 def search(self,scope,q):
  if scope not in ('web','wiki','github'):raise ValueError('Wybierz publiczne źródło wyszukiwania.')
  q=web_search.check_query(q);found=web_search.search(q) if scope=='web' else web_search.specialized(scope,q);links=[]
  for row in found.get('links',[])[:5]:
   try:public_web.validate(row['url']);label=public_web.clean(row['label'],160);snippet=public_web.clean(row.get('snippet',''),180)
   except (ValueError,TypeError,KeyError):continue
   if label:links.append({'url':row['url'],'label':label,'snippet':snippet})
  if not links:raise ValueError('Nie potwierdziłem publicznych wyników.')
  evidence={'kind':'search','query':q,'links':links}
  if scope!='web':evidence['scope']=scope
  if scope=='web' and found.get('scope') in ('wiki','github'):evidence['scope']=found['scope']
  return self.push({'address':q,'text':web_search.format_result({'query':q,'provider':found['provider'],'links':links}),'links':links,'visual':None,'anchor':evidence})
 def action(self,chat,data):
  op=data.get('op')
  try:
   if op=='view':return self.view()
   if op=='source067':
    import browser_source067
    # Only currently displayed assistant result; no browser action for an
    # arbitrary caller-supplied URL or a stale chat bubble.
    current=chat.db.execute("SELECT id,role FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
    if not current or current[1]!="assistant" or type(data.get("message")) is not int or data["message"]!=current[0]:raise ValueError("Wybierz bieżące źródło.")
    saved=browser_source067.snapshot(chat.last_anchor(),data.get("number"),data.get("url"))
    if saved is None:raise ValueError("Nie potwierdziłem źródła.")
    return self.push(saved)
   if op=='open':return self.open(data.get('address'))
   if op=='search':return self.search(data.get('scope'),data.get('query'))
   if op=='link':
    e=self.check_current(data);i=data.get('index')
    if type(i) is not int or not 1<=i<=len(e['links']):raise ValueError('Wybierz link z bieżącego odczytu.')
    return self.open(e['links'][i-1]['url'])
   if op in ('back','forward'):
    self.check_current(data);src,dst=(self.back,self.forward) if op=='back' else (self.forward,self.back)
    if not src:return self.view('Brak dalszego odczytu w historii.')
    dst.append(self.current);self.current=src.pop();return self.view('Zapisany odczyt z historii, bez ponownego połączenia.')
   if op=='share':
    e=self.check_current(data)
    chat.add('user','Przenieś do rozmowy odczyt: '+e['address'])
    return {**self.view('Przeniesiono zapisany odczyt do rozmowy, bez ponownego pobierania.'),'chat':chat.result(e['text'],anchor=copy.deepcopy(e['anchor']))}
   raise ValueError('Nieobsługiwana operacja przeglądarki.')
  except (ValueError,KeyError,AttributeError,TypeError,OSError,TimeoutError,http.client.HTTPException) as error:
   return self.view('Nie potwierdziłem operacji ('+public_web.issue(error)+'). Poprzedni odczyt pozostaje bez zmian.')
