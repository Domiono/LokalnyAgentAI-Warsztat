"""Combine previously captured evidence from the current research only, no network."""
import re
import public_web,research,capture_time053,research_audit059
from natural_chat import fold
MAX=9
def requested(text):
 return bool(re.fullmatch(r"(?:(?:podsumuj|zbierz|zestaw|pokaz) (?:wszystkie |laczn(?:e|ie) )?(?:zapisane |odczytane |znalezione )?zrodla (?:z tego researchu|z wszystkich rund|z calego wyszukiwania)|podsumuj wszystkie znalezione zrodla)[.!?]*",fold(text)))
def saved_rows(rows,q):
 out=[];seen=set()
 if not isinstance(rows,(list,tuple)):return out
 for row in rows[:MAX]:
  if not isinstance(row,dict) or row.get("kind")!="web":continue
  url=row.get("url");values=row.get("excerpts")
  if not isinstance(url,str) or not isinstance(values,list) or url in seen:continue
  try:public_web.validate(url)
  except (ValueError,TypeError):continue
  clean=list(dict.fromkeys(public_web.clean(v,350) for v in values[:32] if isinstance(v,str) and public_web.clean(v,350)))
  if not clean:continue
  cited=research_audit059.quoted(row)
  body=research_audit059.passages(row)
  match=body or research._rank(clean,q)
  excerpts=list(dict.fromkeys(match+clean))[:max(2,len(cited))]
  saved={"kind":"web","url":url,"excerpts":excerpts}
  if cited:
   saved["citation_indexes"]=list(range(len(set(cited))))
   if len(body)>len(cited) and len(cited)<len(excerpts):
    saved["body_indexes"]=list(range(len(excerpts)))
  if type(row.get("read_at_epoch_ms")) is int:saved["read_at_epoch_ms"]=row["read_at_epoch_ms"]
  if isinstance(row.get("source_dates065"),dict):saved["source_dates065"]=row["source_dates065"]
  if isinstance(row.get("source_identity065"),dict):saved["source_identity065"]=row["source_identity065"]
  import section_evidence066
  if section_evidence066.saved_label(row):
   ctx=row["section_context066"];value=row["excerpts"][ctx["body_index"]]
   if value in excerpts and excerpts.index(value) in saved.get("citation_indexes",[]):saved["section_context066"]={"heading":ctx["heading"],"body_index":excerpts.index(value)}
  out.append(saved);seen.add(url)
 return out
def combine(a):
 if not isinstance(a,dict) or a.get("kind")!="research" or not isinstance(a.get("research_query"),str):return "Najpierw wykonaj publiczny research.",None
 rows=saved_rows(a.get("research_all",[]),a["research_query"])
 if not rows:return "Nie ma potwierdzonych zapisanych odczytów z tego researchu.",a
 links=[r["url"] for r in rows]
 out=[f"Zapisane odczyty z tego researchu: {len(rows)} źródeł. Bez ponownego wyszukiwania i bez pobierania stron."]
 for i,r in enumerate(rows,1):
  import section_evidence066
  out.extend([f"[S{i}] {r['url']}",capture_time053.label(r)])
  ctx=section_evidence066.saved_label(r)
  if ctx:out.append(ctx)
  out.append("• „"+r["excerpts"][0]+"”")
 out.append("To zebrane wcześniej przeczytane fragmenty, nie nowe potwierdzenie. Nie oceniam automatycznie zgodności lub niezależności źródeł.")
 return "\n".join(out),{**a,"sources":links,"read_sources":rows,"research_bundle":True}
