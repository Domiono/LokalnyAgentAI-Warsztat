"""Public Stack Overflow question search via official read-only API, no key or posting.
https://api.stackexchange.com/docs/advanced-search
https://api.stackexchange.com/docs/throttle
"""
import gzip,html,io,json,re,time
from urllib.parse import urlencode,urlsplit
import public_web
HOST="api.stackexchange.com";CAP=512*1024
CACHE={};BACKOFF=0.0
def parse(raw,encoding,query):
 global BACKOFF
 if len(raw)>CAP:raise ValueError("Odpowiedź przekracza limit.")
 if encoding.lower()=="gzip" or raw.startswith(b"\x1f\x8b"):
  try:
   with gzip.GzipFile(fileobj=io.BytesIO(raw)) as f:raw=f.read(CAP+1)
  except (OSError,EOFError) as e:raise ValueError("Niepoprawna kompresja API.") from e
 elif encoding.lower() not in ("","identity"):raise ValueError("Nieobsługiwane kodowanie.")
 if len(raw)>CAP:raise ValueError("Odpowiedź przekracza limit.")
 d=json.loads(raw)
 if not isinstance(d,dict):raise ValueError("Niepoprawna odpowiedź.")
 backoff=d.get("backoff")
 if type(backoff) is int and backoff>0:BACKOFF=max(BACKOFF,float("inf") if backoff>10**12 else time.monotonic()+backoff)
 if d.get("quota_remaining")==0:BACKOFF=max(BACKOFF,time.monotonic()+3600)
 if d.get("error_id") or not isinstance(d.get("items"),list):raise ValueError("Publiczne API nie zwróciło listy pytań.")
 links=[];seen=set()
 for row in d["items"][:5]:
  if not isinstance(row,dict):continue
  qid=row.get("question_id");url=row.get("link");title=row.get("title")
  if type(qid) is not int or qid<=0 or not isinstance(url,str) or not isinstance(title,str):continue
  try:
   host,path=public_web.validate(url)
   if host!="stackoverflow.com" or not re.fullmatch(r"/questions/"+str(qid)+r"(?:/[A-Za-z0-9_~%-]+)?/?",path):continue
  except (ValueError,TypeError):continue
  label=public_web.clean(html.unescape(title),160)
  if not label or qid in seen:continue
  seen.add(qid);accepted=type(row.get("accepted_answer_id")) is int and row["accepted_answer_id"]>0
  links.append({"url":url,"label":label,"snippet":"Pytanie ma zaakceptowaną odpowiedź. Nie odczytałem jeszcze jej treści." if accepted else "Wynik wyszukiwania pytania; treść odpowiedzi niepotwierdzona."})
 if not links:raise ValueError("Nie uzyskałem potwierdzonych publicznych pytań.")
 return {"query":query,"links":links,"provider":"Stack Overflow — oficjalne API publicznych pytań, nie zweryfikowane odpowiedzi","scope":"stack"}
def search(query):
 from web_search import check_query
 import copy
 global BACKOFF
 q=check_query(query);now=time.monotonic();cached=CACHE.get(q.lower())
 if cached and now-cached[0]<60:
  r=copy.deepcopy(cached[1]);r["provider"]+=" (zapisany odczyt, bez ponownego łączenia)";return r
 if BACKOFF>now:raise ValueError("API wymaga przerwy; nie ponawiam odczytu.")
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request("GET","/2.3/search/advanced?"+urlencode({"site":"stackoverflow","q":q,"pagesize":5,"sort":"relevance","order":"desc","answers":1}),headers={"Accept":"application/json","Accept-Encoding":"gzip","Connection":"close","User-Agent":"BobAI/0.56 public question search"})
  response=conn.getresponse()
  if response.status==429:public_web.record_rate_limit(HOST,response.getheader("Retry-After"))
  if response.status!=200:raise ValueError("Publiczne API zwróciło HTTP "+str(response.status)+".")
  if not response.getheader("Content-Type","").lower().startswith("application/json"):raise ValueError("Nieobsługiwana odpowiedź API.")
  result=parse(response.read(CAP+1),response.getheader("Content-Encoding",""),q)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[q.lower()]=(time.monotonic(),copy.deepcopy(result))
  return result
 finally:conn.close()
