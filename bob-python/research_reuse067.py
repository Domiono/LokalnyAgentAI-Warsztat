"""Use actual already-read evidence before searching for a natural new facet."""
import page_evidence,research_audit059,source_links053,public_web
def answer(a,plan):
 if not isinstance(a,dict) or a.get("kind")!="research" or plan is None or plan[2] is not None:return None
 root,q,_=plan
 if a.get("research_direct") or a.get("research_provider061","web")!="web":return None
 keys=page_evidence.local_keys(q);root_keys=page_evidence.local_keys(root)
 if not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS or not (keys-root_keys):return None
 links=source_links053.verified(a);rows=a.get("read_sources")
 if not isinstance(rows,list) or len(links)!=len(rows):return None
 found=[];seen=set()
 for i,url in links:
  key=public_web.validate(url)
  if key in seen:continue
  seen.add(key)
  row=rows[i-1]
  matches=page_evidence.matches(research_audit059.passages(row),keys)
  full=next((v for matched,_,v in matches if matched==keys),None)
  if full:
   found.append((i,url,full))
 if not found:return None
 out=["W poprzednio odczytanych źródłach jest już fragment zawierający cały temat i nowe zagadnienie. Nie wysyłałem nowego zapytania ani nie pobierałem stron ponownie."]
 for i,url,v in found[:3]:out.append(f"[S{i}] {url}\n• „{v}”")
 out.append("To zapisany odczyt, nie nowe potwierdzenie aktualności ani pełna ocena prawdziwości.")
 return "\n".join(out)
