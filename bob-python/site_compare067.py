"""Natural two bare-domain comparison from actual scoped pages, no search engine."""
import re
from natural_chat import fold
import public_web,site_question066,research_refine061,page_evidence,research_checks059,research_stop059,research_audit059
HOLD="Podaj dwie różne publiczne domeny i wspólne kryterium, np. „Porównaj cennik wynajmu na example.com i example.org”."
D=r"[a-z0-9.-]+"
def request(text):
 if not isinstance(text,str) or len(text)>220:return None
 t=fold(text).strip().rstrip(" .!?")
 patterns=(
  rf"(?:porownaj|zestaw|czym roznia sie)\s+(.+?)\s+na\s+(?:stronie\s+)?({D})\s+(?:i|oraz|z)\s+(?:stronie\s+)?({D})",
  rf"(?:porownaj|zestaw|czym roznia sie)\s+({D})\s+(?:i|oraz|z)\s+({D})\s+(?:pod katem|pod wzgledem|w sprawie|wedlug)\s+(.+)",
 )
 m=re.fullmatch(patterns[0],t)
 if m:q,u,v=m.groups()
 else:
  m=re.fullmatch(patterns[1],t)
  if not m:return None
  u,v,q=m.groups()
 if not public_web.DOMAIN.fullmatch(u) or not public_web.DOMAIN.fullmatch(v):return None
 if len(public_web.domains(text))!=2 or u.removeprefix("www.")==v.removeprefix("www.") or site_question066.PRIVATE.search(q):return ()
 q=research_refine061.safe(q)
 if not q or not re.fullmatch(r"[a-z0-9 .()+_-]+",q) or not 1<=len(page_evidence.local_keys(q))<=page_evidence.MAX_QUERY_TERMS:return ()
 try:public_web.validate("https://"+u);public_web.validate("https://"+v)
 except ValueError:return ()
 return u,v,q
def run(spec,progress=None,preview=None):
 if not spec:return HOLD,None
 u,v,q=spec;rows=[];groups=[];out=[f"Porównuję publiczne witryny {u} i {v}. Temat: {q}. Bez ogólnej wyszukiwarki."]
 for domain in (u,v):
  research_stop059.check()
  def observe(e):
   if preview:preview({**e,"title":domain+" — "+e.get("title",""),"text":e.get("text","").replace("źródło [S","odczyt [R")})
  answer,anchor=site_question066.run((domain,q),progress,observe,max_sub=3)
  research_stop059.check()
  out.append("\n"+domain+":")
  if not anchor:out.append("Nie potwierdziłem pasującego tekstu w dostępnych odczytach tej witryny.");groups.append([]);continue
  collected=[]
  for row in anchor["read_sources"][:2]:
   parts=research_audit059.quoted(row)
   if not parts:continue
   rows.append(row);n=len(rows);collected.append((n,parts))
   out.append(f"[S{n}] {row['url']}\n"+"\n".join("• „"+p+"”" for p in parts))
  groups.append(collected)
 if not rows:return "\n".join(out+["Nie potwierdziłem porównania; nie zgaduję."]),None
 if not all(groups):out.append("Jedna witryna nie dała porównywalnego odczytu. Nie wybieram zwycięzcy.")
 else:
  comparisons=[research_checks059.pair_summary(a,x,b,y) for a,x in groups[0] for b,y in groups[1]]
  concrete=[t for t in comparisons if not t.startswith("Nie rozpoznałem")]
  out.extend(list(dict.fromkeys(concrete)) if concrete else comparisons[:1])
 out.append("To literalne porównanie dostępnych fragmentów, nie potwierdzona aktualna oferta ani niezależna ocena przewagi.")
 return "\n".join(out),{"kind":"research","sources":[r["url"] for r in rows],"read_sources":rows,"research_bundle":True,"compare_topic067":q,"compare_sites067":[u,v]}
