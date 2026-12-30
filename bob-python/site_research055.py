"""Explicit single-site public research; never fall back to another domain."""
import re
from urllib.parse import urlsplit
import public_web,web_search,research,research_more054
DOMAIN=r"[A-Za-z0-9](?:[A-Za-z0-9.-]{1,250}[A-Za-z0-9])?"
HEAD=r"(?:sprawdź|sprawdz|znajdź|znajdz|wyszukaj|poszukaj|szukaj)(?:\s+mi)?"
SCOPE=r"(?:na\s+stronie|w\s+witrynie)"
def host(value):
 if not isinstance(value,str):raise ValueError("Niepoprawna domena.")
 h=value.lower().removeprefix("www.")
 public_web.validate("https://"+h)
 if len(h)>100:raise ValueError("Domena za długa.")
 return h
def request(text):
 m=re.fullmatch(rf"(?iu){HEAD}\s+{SCOPE}\s+({DOMAIN})(?:\s*[,;:]\s*|\s+)(.+)",text.strip())
 if m:
  domain,q=m[1],m[2]
 else:
  m=re.fullmatch(rf"(?iu){HEAD}\s+(.+?)\s+{SCOPE}\s+({DOMAIN})[.!?]?",text.strip())
  if not m:return None
  q,domain=m[1],m[2]
 try:
  h=host(domain);q=web_search.check_query(q.strip(" .!?"))
  if len(q)>180 or re.search(r"(?i)\bsite\s*:|[\\/]|[\r\n]",q) or public_web.domains(q):raise ValueError("Jedna domena i publiczne hasło.")
  return h,q
 except ValueError:return ("","")
def matches(url,domain):
 try:
  h,_=public_web.validate(url);return host(h)==host(domain)
 except (ValueError,TypeError):return False
def search(domain,q):
 domain=host(domain);q=web_search.check_query(q)
 if len(q)>180 or re.search(r"(?i)\bsite\s*:|[\\/]",q) or public_web.domains(q):raise ValueError("Niepoprawne publiczne hasło.")
 result=web_search.general_html("site:"+domain+" "+q)
 rows=result.get("links",[])
 rows=[row for row in rows[:5] if isinstance(row,dict) and matches(row.get("url"),domain)]
 if not rows:raise ValueError("Brak wyników w wybranej domenie.")
 return {"query":q,"links":rows,"provider":"Wyłącznie "+domain+" (publiczne wyszukiwanie HTML)","site_host":domain}
def run(domain,q,progress=None,preview=None,exclude=()):
 domain=host(domain)
 answer,links,sources=research.run(q,q,search=lambda text:search(domain,text),progress=progress,preview=preview,exclude=exclude)
 return f"Badam tylko domenę {domain}.\n"+answer,links,sources
def anchor(domain,q,links,sources,prior=(),rounds=1,all_rows=()):
 # Preserve the explicit scope on continuation and through normal saved research views.
 return {**research_more054.anchor(q,links,sources,prior,rounds,all_rows),"research_site":host(domain)}
