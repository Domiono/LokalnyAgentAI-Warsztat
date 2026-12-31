"""Automatic restricted-provider recovery after a successful general search
whose actual page reads contained no useful evidence. No retries of blocked general providers.
"""
import http.client
import public_web,research,research_audit059,research_refine061,web_search,page_evidence,research_stop059,research_numbers066,research_focus066
PREFIX="Wyniki wyszukiwania: Publiczne wyniki DuckDuckGo (HTML, bez logowania)."
def run(question,q,progress=None,preview=None):
 visited=[]
 def observe(event):
  try:
   u=event["url"];public_web.validate(u)
   if u not in visited:visited.append(u)
  except (ValueError,TypeError,KeyError):pass
  if preview:preview(event)
 answer,links,sources=research.run(question,q,progress=progress,preview=observe,prefer_full=True)
 # A structured row is already actual evidence, not a failed prose read.
 if any(r.get("table_rows069") is True for r in sources):return answer,links,sources
 # One bounded second attempt using exact established technical equivalents
 # when ordinary DDG returned no full body evidence. Never retry a blocked
 # provider; do not spend a third search after this route.
 import research_bilingual067
 provider_ok=(answer.startswith(PREFIX) or ("Zakres: "+PREFIX.removeprefix("Wyniki wyszukiwania: ")) in answer) and ("Nieudane: limit" not in answer or "Nieudane: limit 0, błąd odczytu 0," in answer)
 if provider_ok and (not links or "Pierwszeństwo pełnych dopasowań: 0;" in answer) and not any(r.get("section_context066") for r in sources):
  bilingual=research_bilingual067.plan(q)
  if bilingual:
   target,changes=bilingual;research_stop059.check()
   if progress:progress("Sprawdzam także angielskie odpowiedniki techniczne…")
   second,new_links,new_sources=research.run(target,target,search=lambda _:web_search.general_html(target),progress=progress,preview=lambda e:observe({**e,"text":e.get("text","").replace("źródło [S","odczyt [R")}),exclude=visited,prefer_full=True)
   research_stop059.check()
   heading="Druga próba w języku angielskim, wyłącznie znane odpowiedniki: "+", ".join(a+" → "+b for a,b in changes)+". "
   if new_links and "Pierwszeństwo pełnych dopasowań: 0;" not in second:return heading+"Cytuję rzeczywiste fragmenty w języku źródła.\n"+second,new_links,new_sources
   return heading+"Nie potwierdziłem mocniejszego odczytu. Zachowuję wynik pierwszej próby.\n"+answer,links,sources
 # Retry only after an actual successful general-provider read with weak
 # evidence. Never retry a blocked or unavailable provider.
 if links and ("Zakres: "+PREFIX.removeprefix("Wyniki wyszukiwania: ")) in answer and ("Nieudane: limit" not in answer or "Nieudane: limit 0, błąd odczytu 0," in answer):
  focused=research_focus066.plan(q,sources)
  if focused:
   research_stop059.check()
   if progress:progress("Słabe dopasowanie; zawężam zapytanie do dokładnej frazy: "+focused)
   def retry(_):
    return web_search.general_html(focused)
   second,new_links,new_sources=research.run(question,q,search=retry,progress=progress,preview=lambda e:observe({**e,"text":e.get("text","").replace("źródło [S","odczyt [R")}),exclude=visited,prefer_full=True)
   research_stop059.check()
   if new_links and "Pierwszeństwo pełnych dopasowań: 0;" not in second:
    return "Dopytałem wyszukiwarkę dokładniejszą frazą: "+focused+". Pierwsza próba miała tylko częściowe dopasowania.\n"+second,new_links,new_sources
   return "Dopytałem wyszukiwarkę dokładniejszą frazą: "+focused+". Nie uzyskałem mocniejszego odczytu; zachowuję pierwsze częściowe wyniki.\n"+answer,links,sources
 if links or not answer.startswith(PREFIX):return answer,links,sources
 keys=page_evidence.local_keys(q)
 if not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS or not research_refine061.safe(q):return answer,links,sources
 # Provider-level failure has its own existing recovery in web_search.search.
 # This branch runs only after a successful general result with no useful body.
 scope=web_search.fallback_scope(q)
 label="publicznych repozytoriach GitHub" if scope=="github" else "polskiej Wikipedii"
 research_stop059.check()
 if progress:progress("Brak pasujących stron; sprawdzam w "+label+"…")
 def search(text):
  found=web_search.specialized(scope,text)
  host="github.com" if scope=="github" else "pl.wikipedia.org"
  selected=[]
  for row in found.get("links",[])[:5]:
   try:
    if public_web.validate(row["url"])[0]==host:selected.append(row)
   except (ValueError,TypeError,KeyError):continue
  return {**found,"links":selected}
 def preview_recovery(e):observe({**e,"text":e.get("text","").replace("źródło [S","odczyt [R")})
 _,fallback,rows=research.run(question,q,search=search,progress=progress,preview=preview_recovery,exclude=visited,prefer_full=True)
 research_stop059.check()
 kept=[];out=["Ogólne wyniki nie dały pasującego tekstu. Sprawdziłem dodatkowo tylko publiczny zakres: "+label+"."]
 for url,row in zip(fallback,rows):
  if not isinstance(row,dict) or row.get("url")!=url:continue
  body=research_audit059.passages(row)
  matches=[v for matched,_,v in page_evidence.matches(body,keys) if matched==keys and research_numbers066.permits(v,research_numbers066.constraints(q))][:2]
  if not matches:continue
  # The restricted fallback must keep the actual indexed body, not just
  # displayed citations. This permits later local refinement and explicit
  # follow-up of observed references without another general search.
  saved={k:row[k] for k in ("kind","url","host","read_at_epoch_ms","source_dates065","source_identity065","links","external_refs068","internal_refs069") if k in row}
  passages=list(dict.fromkeys(matches+body))[:32]
  saved.update(excerpts=passages,citation_indexes=list(range(len(matches))),body_indexes=list(range(len(passages))))
  kept.append(saved)
  out.append(f"[S{len(kept)}] {url}\n"+"\n".join("• „"+v+"”" for v in matches))
 if not kept:out.append("Nadal nie potwierdziłem pasującego odczytu. Nie zgaduję odpowiedzi.")
 else:out.append("To ograniczony zakres źródeł, nie niezależne potwierdzenie kompletnej odpowiedzi.")
 return "\n".join(out),[r["url"] for r in kept],kept
