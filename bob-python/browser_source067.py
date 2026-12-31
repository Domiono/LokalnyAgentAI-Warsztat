"""Saved current numbered research source for Bob's own text browser."""
import copy
import public_web,research_audit059,source_links053,capture_time053
def snapshot(a,number,url):
 if not isinstance(a,dict) or a.get("kind")!="research" or type(number)!=int or (number,url) not in source_links053.verified(a):return None
 row=a["read_sources"][number-1];parts=research_audit059.passages(row)
 if not parts:return None
 host=public_web.validate(url)[0];links=[]
 for item in row.get("links",[])[:8] if isinstance(row.get("links"),list) else []:
  try:
   u=item["url"];label=public_web.clean(item["label"],160)
   if label and public_web.validate(u)[0].removeprefix("www.")==host.removeprefix("www."):links.append({"url":u,"label":label})
  except (ValueError,TypeError,KeyError,AttributeError):continue
 anchor={"kind":"web","url":url,"host":host,"links":links,"excerpts":parts}
 for k in ("read_at_epoch_ms","source_dates065","source_identity065"):
  if k in row:anchor[k]=copy.deepcopy(row[k])
 text=f"Zachowany odczyt źródła S{number}: {url}\n"+capture_time053.label(row)+"\nFragmenty treści, nie pełna strona. Bez ponownego połączenia.\n"+"\n".join("• „"+v+"”" for v in parts)
 return {"address":url,"text":text,"links":links,"visual":url,"anchor":anchor}
