"""One natural public site question, homepage and bounded same-origin exploration."""
import re,http.client
import public_web,page_evidence,site_explore065,research_stop059,web_search
HOLD="Podaj jeden publiczny temat dotyczący witryny. Nie odczytuję kont ani prywatnych danych."
HEAD=r"(?:jaki jest|jaka jest|jakie sa|gdzie (?:jest|sa|znajde)|czy (?:jest|sa|znajde|mozna znalezc)|co (?:wiadomo|napisano) o)"
PATTERN=re.compile(r"^"+HEAD+r"\s+(.+?)\s+(?:na|w)\s+(?:(?:stronie|witrynie|portalu|serwisie)\s+)?([a-z0-9.-]+)[?!. ]*$")
PRIVATE=re.compile(r"\b(?:moj\w*|twoj\w*|nasz\w*|mnie|mam|konto\w*|logow\w*|hasl\w*|prywatn\w*|adres\w*|pesel\w*|token\w*|dane|projekt\w*|plik\w*)\b")
def request(text):
 if not isinstance(text,str) or len(text)>200:return None
 match=PATTERN.fullmatch(public_web.fold(text).strip())
 if not match:return None
 q,domain=match.groups();domain=domain.rstrip(".")
 if not public_web.DOMAIN.fullmatch(domain):return None
 if len(public_web.domains(text))!=1 or PRIVATE.search(q):return ()
 try:
  public_web.validate("https://"+domain)
  if not re.fullmatch(r"[a-z0-9 .()+_-]+",q):return ()
  q=web_search.check_query(q)
  if not 1<=len(page_evidence.local_keys(q))<=page_evidence.MAX_QUERY_TERMS:return ()
  return domain,q
 except ValueError:return ()
def run(spec,progress=None,preview=None,max_sub=4):
 if not spec:return HOLD,None
 domain,q=spec;research_stop059.begin();research_stop059.check()
 if progress:progress("Otwieram stronę główną: "+domain)
 try:
  page=public_web.read_site(domain);research_stop059.check();a=page_evidence.anchor(page)
  if public_web.validate(a["url"])[0].removeprefix("www.")!=domain.removeprefix("www."):raise ValueError("Inna domena")
 except (ValueError,OSError,TimeoutError,http.client.HTTPException,KeyError,TypeError):
  return "Nie udało mi się odczytać publicznej strony "+domain+". Nie zgaduję odpowiedzi.",None
 keys=page_evidence.local_keys(q)
 body=[v for v in (page.get("evidence") or page.get("paragraphs",[])) if isinstance(v,str) and 30<=len(v)<=350 and v!=page.get("title") and v not in page.get("headings",[])]
 hits=[v for found,_,v in page_evidence.matches(body,keys) if found==keys][:2]
 rows=[]
 if hits:
  saved={k:a[k] for k in ("kind","url","read_at_epoch_ms","source_dates065","source_identity065") if k in a}
  saved.update(excerpts=hits,citation_indexes=list(range(len(hits))));rows.append(saved)
 if preview:preview({"url":a["url"],"title":page.get("title","") or "Strona główna","text":"Odczyt strony głównej. "+(hits[0] if hits else "Brak tekstu zawierającego wszystkie hasła.")})
 detail,extra=site_explore065.run(a,q,progress,preview,limit=max_sub)
 research_stop059.check()
 if extra:rows.extend(extra["read_sources"][:3-len(rows)])
 out=["Odczytałem stronę główną i sprawdziłem dostępne podstrony wyłącznie "+domain+".",detail.split("\n",1)[0]]
 if not rows:return "\n".join(out+["Nie potwierdziłem pasującego tekstu. To nie oznacza braku informacji w całej witrynie."]),None
 for i,row in enumerate(rows,1):
  out.append(f"[S{i}] {row['url']}\n"+"\n".join("• „"+v+"”" for v in row["excerpts"]))
 out.append("To zapisane fragmenty z jednej witryny; brak niezależnego porównania.")
 return "\n".join(out),{"kind":"research","sources":[v["url"] for v in rows],"read_sources":rows,"research_site":public_web.validate(a["url"])[0],"site_question066":True}
