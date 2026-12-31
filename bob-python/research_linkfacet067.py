"""Natural research follow-up first checks relevant already-observed same-origin links."""
import public_web,research,page_evidence,research_audit059,source_links053,research_more054,research_stop059
from urllib.parse import unquote,urlsplit
def candidates(a,plan,aspect):
 if not isinstance(a,dict) or a.get("kind")!="research" or plan is None or plan[2] is not None:return []
 root,q,_=plan
 if a.get("research_direct") or a.get("research_provider061","web")!="web":return []
 needed=page_evidence.local_keys(aspect)
 if not 1<=len(needed)<=page_evidence.MAX_QUERY_TERMS:return []
 rows=a.get("read_sources");verified=source_links053.verified(a)
 if not isinstance(rows,list) or len(verified)!=len(rows):return []
 seen={public_web.validate(url) for _,url in verified};out=[]
 for n,url in verified:
  origin=public_web.validate(url)[0].removeprefix("www.")
  row=rows[n-1]
  if not research_audit059.quoted(row):continue
  import internal_references069
  body=research_audit059.passages(row)
  internal=row.get(internal_references069.KEY,[])
  links=row.get("links",[])
  # Actual body provenance first, legacy numbered navigation still available.
  candidates=[]
  if isinstance(internal,list):
   for item in internal[:8]:
    if not isinstance(item,dict) or not isinstance(item.get("label"),str):continue
    context=item.get("context")
    if context in body and item["label"] in context and internal_references069.eligible(item.get("url"),url):
     candidates.append((item,context))
  if isinstance(links,list):candidates.extend((item,"") for item in links[:8])
  for item,context in candidates:
   try:
    target=item["url"];key=public_web.validate(target);label=item["label"]
    if not isinstance(label,str) or key in seen or key[0].removeprefix("www.")!=origin:continue
    path=unquote(urlsplit(target).path)
    if path.lower().endswith((".pdf",".zip",".apk",".exe",".msi",".docx",".xlsx")):continue
    hits=page_evidence.matches([label[:100]+" "+path.replace("/"," ").replace("-"," ")+" "+context],needed)
    if not hits or hits[0][0]!=needed:continue
    seen.add(key);out.append((target,n,label[:100]))
   except (ValueError,TypeError,KeyError,AttributeError):continue
   if len(out)>=2:return out
 return out
def run(a,plan,aspect,progress=None,preview=None):
 found=candidates(a,plan,aspect);attempted=[]
 if not found:return None,None,attempted
 root,q,_=plan
 keys=page_evidence.local_keys(q)
 if not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:return None,None,attempted
 if progress:progress("Sprawdzam pasujące odnośniki z wcześniej odczytanych źródeł…")
 def read(url):
  attempted.append(url);return public_web.read_url(url)
 def observed(e):
  if preview:preview({**e,"text":e.get("text","").replace("źródło [S","odczyt [R")})
 _,urls,rows=research.run(q,q,search=lambda _:{"provider":"Odnośniki z poprzednich odczytów","links":[{"url":u,"label":label} for u,_,label in found]},reader=read,progress=progress,preview=observed,prefer_full=True)
 research_stop059.check()
 accepted=[];out=["Nowe zagadnienie sprawdziłem w pasujących odnośnikach z poprzednich źródeł, bez ogólnej wyszukiwarki."]
 for url,row in zip(urls,rows):
  if row.get("url")!=url:continue
  n=next((i for u,i,_ in found if public_web.validate(u)==public_web.validate(url)),None)
  if n is None:continue
  quote=next((v for matched,_,v in page_evidence.matches(research_audit059.passages(row),keys) if matched==keys),None)
  if not quote or quote not in row["excerpts"]:continue
  idx=row["excerpts"].index(quote)
  saved={**row,"citation_indexes":[idx],"body_indexes":sorted(set(row.get("body_indexes",row["citation_indexes"]))|{idx})}
  accepted.append(saved);out.append(f"[S{len(accepted)}] {url} — odnośnik z poprzedniego źródła S{n}\n• „{quote}”")
 if not accepted:return None,None,attempted
 out.append("To odczytane fragmenty powiązanych stron, nie gwarancja niezależnego potwierdzenia.")
 anchor=research_more054.anchor(q,[r["url"] for r in accepted],accepted);anchor["research_topic061"]=root
 return "\n".join(out),anchor,attempted
