"""Public read-only GitHub issue locator restricted to an explicitly named repository."""
import json,re,time
from urllib.parse import urlencode
import public_web
HOST="api.github.com";CAP=512*1024;CACHE={}
REPO=r"([A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9][A-Za-z0-9_.-]{0,79})"
def request(text):
 m=re.fullmatch(r"(?iu)(?:znajdź|znajdz|wyszukaj|sprawdź|sprawdz)\s+(?:zgłoszenia|zgloszenia|błędy|bledy|issues)\s+w\s+repozytorium\s+"+REPO+r"\s+(?:dotyczące|dotyczace|o)\s+(.{2,120})[?!]?",text.strip())
 if not m:return None
 return m[1],m[2].rstrip("?!").strip()
def query(repo,terms):
 from web_search import check_query
 if not re.fullmatch(REPO,repo) or ".." in repo or re.search(r"(?i)secret|credential|password|token|private_key",repo):raise ValueError("Niedozwolona nazwa repozytorium.")
 q=check_query(terms)
 if not re.fullmatch(r"[A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż ._-]{2,120}",q) or any(t.upper() in ("OR","AND","NOT") or t.startswith("-") for t in q.split()):raise ValueError("Podaj zwykłe hasło, bez operatorów i kwalifikatorów.")
 return "repo:"+repo+" is:issue is:public "+q+" in:title"
def parse(raw,repo,terms):
 if len(raw)>CAP:raise ValueError("limit")
 data=json.loads(raw)
 if not isinstance(data,dict) or not isinstance(data.get("items"),list):raise ValueError("response")
 rows=[];seen=set()
 for r in data["items"][:5]:
  if not isinstance(r,dict) or "pull_request" in r:continue
  url,title,num,state=r.get("html_url"),r.get("title"),r.get("number"),r.get("state")
  if type(num) is not int or num<=0 or not isinstance(title,str) or not isinstance(url,str) or state not in ("open","closed"):continue
  try:
   host,path=public_web.validate(url)
   if host!="github.com" or path.lower()!=("/"+repo+"/issues/"+str(num)).lower():continue
  except (ValueError,TypeError):continue
  if num in seen:continue
  seen.add(num);label=public_web.clean(title,160)
  if label:rows.append({"url":url,"label":label,"snippet":"Status zgłoszenia: "+("otwarte" if state=="open" else "zamknięte")+". Nie odczytałem treści ani rozwiązania."})
 if not rows:raise ValueError("Brak potwierdzonych publicznych zgłoszeń w tym repozytorium.")
 return {"query":repo+" — "+terms,"links":rows,"provider":"GitHub — publiczne zgłoszenia (tylko tytuły i status, nie kod ani rozwiązania)","scope":"issues"}
def run(repo,terms):
 q=query(repo,terms);now=time.monotonic();prior=CACHE.get(q.lower())
 if prior and now-prior[0]<60:return {**prior[1],"provider":prior[1]["provider"]+" (zapisany odczyt, bez ponownego łączenia)"}
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request("GET","/search/issues?"+urlencode({"q":q,"per_page":5}),headers={"Accept":"application/vnd.github+json","Accept-Encoding":"identity","Connection":"close","User-Agent":"BobAI/0.56 public issue search"})
  r=conn.getresponse()
  if r.status==429 or r.status==403 and r.getheader("X-RateLimit-Remaining")=="0":public_web.record_rate_limit(HOST,r.getheader("Retry-After"))
  if r.status!=200:raise ValueError("Publiczne API zwróciło HTTP "+str(r.status)+".")
  if not r.getheader("Content-Type","").lower().startswith("application/json") or r.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError("format")
  result=parse(r.read(CAP+1),repo,terms)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[q.lower()]=(time.monotonic(),result);return result
 finally:conn.close()
