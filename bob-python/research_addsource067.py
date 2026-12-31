"""Compare one newly supplied public page with actual saved numbered sources."""
import re,http.client
import public_web,page_evidence,research_audit059,research_refine061,source_links053,research_checks059,capture_time053,research_stop059,research_numbers066
URL=r"https://[^\s<>\x22\x27]+"
HOLD="Najpierw wykonaj publiczny research i podaj jeden nowy adres HTTPS oraz wspólny temat porównania."
def request(text):
 if not isinstance(text,str) or len(text)>350:return None
 patterns=(
  rf"(?iu)(?:porównaj|porownaj|zestaw)\s+(?:te|poprzednie|odczytane|zapisane)\s+(?:źródła|zrodla)\s+z\s+({URL})(?:\s+(?:pod kątem|pod katem|w sprawie|na temat)\s+(.+))?",
  rf"(?iu)czy\s+(?:ten artykuł|ten artykul|ta strona|to źródło|to zrodlo)\s+({URL})\s+(?:zgadza się|zgadza sie|jest zgodn[eya])\s+z\s+(?:tymi|poprzednimi|odczytanymi)\s+(?:źródłami|zrodlami)(?:\s+(?:pod kątem|pod katem|w sprawie|na temat)\s+(.+))?[.!?]*",
 )
 for pattern in patterns:
  m=re.fullmatch(pattern,text.strip())
  if not m:continue
  url=m[1].rstrip("!?.,");q=m[2].strip(" .!?") if m[2] else None
  try:public_web.validate(url)
  except (ValueError,TypeError):return ()
  if q and not research_refine061.safe(q):return ()
  return url,q
 return None
def relevant(row,q):
 keys=page_evidence.local_keys(q);numbers=research_numbers066.constraints(q)
 return [v for found,_,v in page_evidence.matches(research_audit059.passages(row),keys) if found==keys and research_numbers066.permits(v,numbers)][:2]
def run(a,spec,progress=None,preview=None):
 if not spec or not isinstance(a,dict) or a.get("kind")!="research":return HOLD,a
 url,question=spec;q=research_refine061.safe(question or a.get("compare_topic067") or a.get("research_query"))
 prior=source_links053.verified(a);rows=a.get("read_sources")
 if not q or not 1<=len(page_evidence.local_keys(q))<=page_evidence.MAX_QUERY_TERMS or not isinstance(rows,list) or not 1<=len(prior)==len(rows)<=8:return HOLD,a
 target=public_web.validate(url)
 if any(public_web.validate(v)==target for _,v in prior):return "Ten adres już jest w zachowanych źródłach. Użyj odświeżenia, jeśli chcesz go odczytać ponownie.",a
 old=[(i,u,relevant(rows[i-1],q)) for i,u in prior]
 if not any(v for _,_,v in old):return "W poprzednich odczytach nie ma fragmentu zawierającego cały podany temat. Podaj wspólne kryterium; nie zgaduję zgodności.",a
 research_stop059.begin();research_stop059.check()
 if progress:progress("Odczytuję tylko wskazane nowe źródło…")
 try:
  page=public_web.read_url(url);research_stop059.check();fresh=page_evidence.anchor(page)
  if public_web.validate(fresh["url"])!=target:raise ValueError("Zmiana adresu")
  url=fresh["url"]
  body=[v for v in (page.get("evidence") or page.get("paragraphs",[])) if isinstance(v,str) and 30<=len(v)<=350 and v!=page.get("title") and v not in page.get("headings",[])]
  keys=page_evidence.local_keys(q);numbers=research_numbers066.constraints(q)
  matches=[v for found,_,v in page_evidence.matches(body,keys) if found==keys and research_numbers066.permits(v,numbers)][:2]
  if not matches:return "Odczytałem nową stronę, ale nie znalazłem porównywalnego tekstu zawierającego cały temat. Zachowuję poprzednie źródła.",a
  fresh["excerpts"]=list(dict.fromkeys(matches+body))[:32];fresh["citation_indexes"]=list(range(len(matches)));fresh["body_indexes"]=list(range(len(fresh["excerpts"])))
 except (ValueError,OSError,TimeoutError,http.client.HTTPException,KeyError,TypeError):
  return "Nie potwierdziłem odczytu wskazanego adresu. Zachowuję poprzednie źródła; nie zgaduję zgodności.",a
 n=len(rows)+1
 if preview:preview({"url":url,"title":page.get("title","") or "Nowe źródło","text":f"Nowe źródło [S{n}] — rzeczywisty pasujący tekst.\n"+matches[0]})
 out=["Porównuję poprzednio odczytane źródła z jednym wskazanym nowym adresem. Nie pobierałem wcześniejszych stron ponownie.\nTemat: "+q]
 for i,u,parts in old:
  out.append(f"[S{i}] {u}\n"+capture_time053.label(rows[i-1]))
  if parts:
   out.extend("• „"+v+"”" for v in parts)
   out.append(research_checks059.pair_summary(i,parts,n,matches))
  else:out.append("Brak pasującego tekstu w zapisanym odczycie.")
 out.append(f"[S{n}] {url} — nowy odczyt\n"+capture_time053.label(fresh)+"\n"+"\n".join("• „"+v+"”" for v in matches))
 out.append("To literalne porównanie dostępnych fragmentów, nie dowód prawdziwości ani niezależności źródeł.")
 return "\n".join(out),{"kind":"research","sources":[u for _,u in prior]+[url],"read_sources":[*rows,fresh],"research_bundle":True,"compare_topic067":q}
