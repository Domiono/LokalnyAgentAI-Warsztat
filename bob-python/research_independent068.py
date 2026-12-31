"""Explicit request to check observed external references from current actual sources.
No search provider, no automatic outgoing link exploration or independence claim.
"""
import re,http.client
import public_web,public_references068 as refs,research_audit059 as audit,research_refine061,page_evidence,research_numbers066,source_identity065,research_stop059,source_links053,capture_time053,research_more054
HOLD="Najpierw wykonaj publiczny research z zachowanymi źródłami. Nie zgaduję niezależnych adresów."
NO_LINKS="Nie znalazłem pasujących, bezpiecznych odnośników do innych domen w zachowanym tekście źródeł. Nie pobierałem nowych stron."
def requested(text):
 return isinstance(text,str) and bool(re.fullmatch(r"(?:(?:prosze|to|teraz) )?(?:poszukaj|szukaj|znajdz|sprawdz|wyszukaj) (?:innych )?niezaleznych zrodel[.!?]*",public_web.fold(text)))
def publisher(row):
 d=row.get("source_identity065");site=source_identity065.single(d,"site_name");canon=source_identity065.single(d,"canonical")
 return (public_web.fold(site) if site else None,public_web.validate(canon) if canon else None)
def candidates(a,q):
 rows=audit._sources(a);keys=page_evidence.local_keys(q)
 if not rows or len(rows)>7 or not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:return []
 hosts={host for host,_,_ in rows};out=[];seen=set()
 for n,(host,row,parts) in enumerate(rows,1):
  links=row.get(refs.KEY)
  if not isinstance(links,list):continue
  for candidate in links[:8]:
   if not isinstance(candidate,dict):continue
   u,label,context=(candidate.get(k) for k in ("url","label","context"))
   if not isinstance(label,str) or not 3<=len(label)<=100 or not isinstance(context,str) or context not in parts or label not in context or not refs.eligible(u,host):continue
   target=public_web.validate(u)[0].removeprefix("www.")
   if target in hosts or target in seen:continue
   hit=page_evidence.matches([context],keys)
   if not hit or hit[0][0]!=keys:continue
   seen.add(target);out.append((u,n,label))
   if len(out)>=2:return out
 return out
def run(a,progress=None,preview=None):
 if not isinstance(a,dict) or a.get("kind")!="research" or a.get("research_direct") or a.get("research_site") or a.get("compare_sites067"):return HOLD,a
 q=research_refine061.safe(a.get("research_query"))
 if not q:return HOLD,a
 found=candidates(a,q)
 if not found:return NO_LINKS,a
 rows=list(a["read_sources"]);urls=list(a["sources"]);new=0
 out=["Sprawdzam tylko widoczne odnośniki do innych domen z zachowanych publicznych źródeł. Nie wysyłam nowego hasła wyszukiwarce ani nie pobieram poprzednich stron."]
 keys=page_evidence.local_keys(q);nums=research_numbers066.constraints(q)
 research_stop059.begin()
 for u,n,label in found:
  research_stop059.check()
  if progress:progress("Sprawdzam publiczny odnośnik z odczytu S"+str(n)+"…")
  try:
   page=public_web.read_url(u);research_stop059.check();fresh=page_evidence.anchor(page)
   if public_web.validate(fresh["url"])!=public_web.validate(u):raise ValueError("Zmiana adresu")
   body=[v for v in page.get("evidence",[]) if isinstance(v,str) and 30<=len(v)<=350 and v!=page.get("title") and v not in page.get("headings",[])]
   matches=[v for terms,_,v in page_evidence.matches(body,keys) if terms==keys and research_numbers066.permits(v,nums)][:2]
   if not matches:out.append("Odnośnik z [S%d] nie dał pełnego pasującego tekstu."%n);continue
   fresh["excerpts"]=list(dict.fromkeys(matches+body))[:32];fresh["citation_indexes"]=list(range(len(matches)));fresh["body_indexes"]=list(range(len(fresh["excerpts"])))
  except (ValueError,OSError,TimeoutError,http.client.HTTPException,KeyError,TypeError):out.append("Nie potwierdziłem odczytu odnośnika z [S%d]."%n);continue
  i=len(rows)+1;ident=publisher(fresh);same=[];copies=[]
  for j,old in enumerate(rows,1):
   if set(matches)&set(audit.passages(old)):copies.append(j)
   theirs=publisher(old)
   if any(x is not None and x==theirs[k] for k,x in enumerate(ident)):same.append(j)
  if preview:preview({"url":fresh["url"],"title":"Odczyt odnośnika z S"+str(n),"text":"[S%d] rzeczywisty pasujący tekst.\n"%i+matches[0]})
  out.extend([f"[S{i}] {fresh['url']} — odnośnik z [S{n}]",capture_time053.label(fresh),*[f"• „{v}”" for v in matches]])
  if copies:out.append("Powtórzony tekst ze źródeł "+", ".join(f"[S{x}]" for x in copies)+". Nie liczę go jako niezależne potwierdzenie.")
  if same:out.append("Deklarowane wspólne pochodzenie z "+", ".join(f"[S{x}]" for x in same)+".")
  if not copies and not same:out.append("Inna domena z pasującym tekstem; niezależność wydawcy niepotwierdzona.")
  urls.append(fresh["url"]);rows.append(fresh);new+=1
 if not new:return "\n".join(out+["Nie potwierdziłem dodatkowego źródła. Zachowuję wcześniejsze cytaty."]),a
 out.append("To dodatkowe rzeczywiste odczyty, nie dowód prawdziwości ani niezależności źródeł.")
 out.append("Źródła odczytane przez Boba:\n"+"\n".join(f"[S{i}] {u}" for i,u in enumerate(urls,1)))
 kept=research_more054.anchor(q,urls,rows);kept["research_bundle"]=True
 return "\n".join(out),kept
