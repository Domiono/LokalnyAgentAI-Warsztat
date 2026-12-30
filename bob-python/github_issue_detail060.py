"""Public issue plus at most three actual comments, read-only metadata and bounded excerpts."""
import re,json,time
from urllib.parse import urlsplit
import public_web
from github_issues056 import REPO,HOST,CAP
from github_license057 import repo_check
from project_read import scrub
BAD="Nie potwierdziłem publicznego zgłoszenia i komentarzy. Podaj numer i repozytorium lub wybierz wynik wcześniejszego wyszukiwania zgłoszeń."
CACHE={}
ROLES={"OWNER":"właściciel","MEMBER":"członek","COLLABORATOR":"współpracownik","CONTRIBUTOR":"kontrybutor","FIRST_TIME_CONTRIBUTOR":"pierwszy wkład","FIRST_TIMER":"pierwszy udział","MANNEQUIN":"konto historyczne","NONE":"brak deklarowanego związku"}
def request(text):
 m=re.fullmatch(r'(?iu)(?:przeczytaj|odczytaj|pokaż|pokaz)\s+(?:zgłoszenie|zgloszenie|issue)\s+#?([1-9][0-9]{0,8})\s+w\s+repozytorium\s+'+REPO+r'[?!]?',text.strip())
 if m:return m[2],int(m[1])
 m=re.fullmatch(r'(?iu)(?:przeczytaj|odczytaj|pokaż|pokaz)\s+(?:zgłoszenie|zgloszenie|issue)\s+(?:nr\.?\s*)?([1-9][0-9]?)[?!]?',text.strip())
 return ("",int(m[1])) if m else None
def selected(anchor,number):
 if not isinstance(anchor,dict) or anchor.get("kind")!="search" or anchor.get("scope")!="issues":raise ValueError(BAD)
 rows=anchor.get("links")
 if not isinstance(rows,list) or not 1<=number<=min(5,len(rows)):raise ValueError(BAD)
 url=rows[number-1]["url"];host,path=public_web.validate(url)
 m=re.fullmatch("/"+REPO+r"/issues/([1-9][0-9]{0,8})",path)
 if not m or host!="github.com":raise ValueError(BAD)
 return repo_check(m[1]),int(m[2])
def excerpt(body):
 if not isinstance(body,str):return "(brak tekstu)"
 text=[];fenced=False
 for line in body.splitlines()[:100]:
  l=line.strip()
  if l.startswith(("```","~~~")):fenced=not fenced;continue
  if fenced or not l or l.startswith(("#","<","![")) or scrub(l)!=l or re.search(r"https?://|@|[\x00-\x1f]|-----BEGIN |github_pat_|ghp_",l,re.I):continue
  # Only short public text excerpts; do not make embedded markup or links active.
  l=re.sub(r'[`*_<>\[\]()]',' ',l)
  text.extend(l.split())
  if len(text)>=20:break
 return " ".join(text[:20])[:220] or "(brak bezpiecznego fragmentu tekstu)"
def link(repo,n):return "https://github.com/"+repo+"/issues/"+str(n)
def api_issue(repo,n):return "https://api.github.com/repos/"+repo+"/issues/"+str(n)
def parse_issue(raw,repo,n):
 if len(raw)>CAP:raise ValueError(BAD)
 d=json.loads(raw);url=link(repo,n)
 if not isinstance(d,dict) or d.get("number")!=n or "pull_request" in d or not isinstance(d.get("title"),str) or not isinstance(d.get("html_url"),str) or d["html_url"].lower()!=url.lower() or not isinstance(d.get("repository_url"),str) or d["repository_url"].lower()!=("https://api.github.com/repos/"+repo).lower() or d.get("state") not in ("open","closed") or type(d.get("comments")) is not int or d["comments"]<0:raise ValueError(BAD)
 title=excerpt(d["title"])
 return {"repo":repo,"n":n,"url":url,"title":title,"state":d["state"],"count":d["comments"],"body":excerpt(d.get("body"))}
def parse_comments(raw,repo,n):
 if len(raw)>CAP:raise ValueError(BAD)
 rows=json.loads(raw)
 if not isinstance(rows,list) or len(rows)>3:raise ValueError(BAD)
 out=[];seen=set()
 for r in rows:
  if not isinstance(r,dict) or type(r.get("id")) is not int or r["id"]<=0 or r["id"] in seen or not isinstance(r.get("issue_url"),str) or r["issue_url"].lower()!=api_issue(repo,n).lower() or not isinstance(r.get("html_url"),str) or r["html_url"].lower()!=(link(repo,n)+"#issuecomment-"+str(r["id"])).lower():raise ValueError(BAD)
  seen.add(r["id"]);out.append((r["id"],ROLES.get(r.get("author_association"),"niepotwierdzony związek"),excerpt(r.get("body"))))
 return out
def render(issue,comments):
 s=f"Publiczne zgłoszenie GitHub #{issue['n']} — {issue['repo']}.\nTytuł: {issue['title']}\nStan: "+("otwarte" if issue["state"]=="open" else "zamknięte")+f"; liczba komentarzy wg API: {issue['count']}.\nKrótki fragment opisu: {issue['body']}."
 for i,(cid,role,body) in enumerate(comments,1):s+=f"\nKomentarz {i} (ID {cid}, związek z repo wg GitHub: {role}): {body}."
 s+=f"\nOdczytano {len(comments)} z maksymalnie 3 pierwszych komentarzy; nie jest to pełna dyskusja ani potwierdzenie rozwiązania. Nie uruchamiam żadnego kodu.\nŹródło: {issue['url']}"
 anchor={"kind":"search","scope":"issue_detail060","query":issue["repo"]+" #"+str(issue["n"]),"links":[{"url":issue["url"],"label":"Publiczne zgłoszenie #"+str(issue["n"]),"snippet":""}]}
 return s,anchor
def fetch(path):
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request("GET",path,headers={"Accept":"application/vnd.github+json","Accept-Encoding":"identity","Connection":"close","User-Agent":"BobAI/0.60 public issue details"})
  r=conn.getresponse()
  if r.status==429 or r.status==403 and r.getheader("X-RateLimit-Remaining")=="0":public_web.record_rate_limit(HOST,r.getheader("Retry-After"))
  if r.status!=200 or not r.getheader("Content-Type","").lower().startswith("application/json") or r.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError(BAD)
  raw=r.read(CAP+1)
  if len(raw)>CAP:raise ValueError(BAD)
  return raw
 finally:conn.close()
def run(cmd,a):
 repo,n=cmd
 if not repo:repo,n=selected(a,n)
 repo_check(repo)
 if not 1<=n<=999999999:raise ValueError(BAD)
 key=(repo.lower(),n);now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:return prior[1][0]+"\nZapisany odczyt, bez ponownego łączenia.",prior[1][1]
 base="/repos/"+repo+"/issues/"+str(n);issue=parse_issue(fetch(base),repo,n)
 comments=parse_comments(fetch(base+"/comments?per_page=3"),repo,n) if issue["count"] else []
 answer=render(issue,comments)
 if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
 CACHE[key]=(time.monotonic(),answer);return answer
