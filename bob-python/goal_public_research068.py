"""One-shot public-read goal controller for the two existing authorized general search routes.
Reuse the established recovery engine and independent source evidence verification.
No model classification, local project context, persistence/replay of network work, or new command grammar.
"""
import re
import goal_contract068 as contract
import research_synthesis068 as synthesis,current_research066,research,research_more054,research_recovery065,research_numbers066,research_audit059,source_links053,page_evidence,public_web,research_stop059,capture_time053,web_search
from personal_memory import sensitive
from project_read import scrub
from natural_chat import fold
SCOPE=contract.digest({"scope":"public-web-read-only","version":1})
TTL_MS=10*60*1000
HOLD="Nie potwierdziłem bezpiecznego planu publicznego odczytu. Nie wysłałem zapytania do internetu."
KEY="goal_public068"
# Only privacy/explicit opt-out veto, not intent routing.
VETO=re.compile(r"\b(?:moj\w*|twoj\w*|nasz\w*|prywatn\w*|konto\w*|adres zamieszkania|gdzie mieszka|numer(?:ze|u)? telefonu|dane osobowe|nr konta|pesel|hasl\w*|token\w*|nie (?:korzystaj|szukaj|sprawdzaj|wyszukuj|przeszukuj) (?:z )?(?:internetu|internecie|sieci)|bez internetu)\b")
# Do not replay old captured text for questions explicitly requiring timeliness,
# even if the existing current-research router did not recognize the phrasing.
FRESH=re.compile(r"\b(?:dzis\w*|dzisiaj|jutro|wczoraj|teraz|obecn\w*|aktualn\w*|najnowsz\w*|ostatni\w*|biezac\w*|ponown\w*|sprawdz\w*|odswiez\w*)\b")

# Ambiguous real-world person address lookups are not authorized public
# research. Generic education about addresses is not an address lookup.
def address_lookup(question,q):
 t=fold(question);v=fold(q)
 return bool(re.search(r"\b(?:adres(?:u|y|em|ie)?|miejsce zamieszkania)\b",v)
    and not re.match(r"^(?:co to(?: jest)?|czym jest|jak dziala)\b",t)
    and not re.search(r"\badres (?:strony|url|ip serwera dns$|ip publicznego serwera$|siedziby (?:firmy|fundacji|urzedu|instytucji)|biura (?:firmy|fundacji|urzedu|instytucji))\b",v))
def authorized(question,q,route):
 if type(question) is not str or type(q) is not str or not 1<=len(question)<=350 or route not in ("natural","explicit","current") or sensitive(question) or scrub(question)!=question or VETO.search(fold(question)) or VETO.search(fold(q)) or address_lookup(question,q) or any(ord(c)<32 for c in question+q):return False
 try:
  if route=="natural" and current_research066.request(question) is not None:return False
  expected=research.query(question) if route=="natural" else current_research066.request(question) if route=="current" else research.explicit_read_query(question)
  return bool(expected) and expected==q and web_search.check_query(q)==q
 except (ValueError,TypeError):return False

def envelope(question,q,route,offline=False):
 if not authorized(question,q,route):return None
 return contract.build(contract.digest(question),SCOPE,[{"id":"public1","tool":"public_research068","args":{"query":q,"route":route},"effect":"local_read" if offline else "public_read"}],network="none" if offline else "public_read",max_steps=1)

def verify(plan,anchor):
 """Independently verify actual exact URL-linked indexed body evidence and coverage."""
 if not contract.valid_plan(plan):raise ValueError("Invalid goal envelope")
 step=plan["steps"][0];q=step["args"]["query"];keys=page_evidence.local_keys(q);nums=research_numbers066.constraints(q)
 verified=[]
 comparison,quotes,_=synthesis.assess(anchor,q,current=step["args"]["route"]=="current",cached=step["effect"]=="local_read")
 full=list(quotes)
 sources=research_audit059._sources(anchor)
 if sources and 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:
  for i,(_,row,_) in enumerate(sources,1):
   body=research_audit059.quoted(row)
   if not body:continue
   verified.append({"source":i,"url":row["url"],"capture_ms":row.get("read_at_epoch_ms"),"body_digest":contract.digest(body)})

 # 'Verified' means actual indexed body match, not truth/independence.
 state=comparison["state"];current=step["args"]["route"]=="current"
 status="verified" if full and state!="conflicting" and not current else "inconclusive"
 note=("Odczytane deklaracje są sprzeczne; zachowuję oba cytaty, nie rozstrzygam odpowiedzi." if state=="conflicting" else
       "Odczytano pasujące fragmenty, lecz nie potwierdzono aktualnego stanu." if current and full else
       "Potwierdziłem dopasowany cytat z odczytanej strony, nie jego prawdziwość ani aktualność." if full else
       "Potwierdziłem kontekst sekcji i cytat, lecz nie samodzielny pełny dowód." if state=="contextual" else
       "Nie potwierdziłem pełnego dopasowania cytatu; nie zgaduję.")
 evidence={"actual_reads":verified,"full_sources":full,"comparison":comparison}
 if not contract.bounded_json(evidence,4096) and "coverage" in comparison:
  compact={**comparison,"coverage":{"digest":contract.digest(comparison["coverage"])}}
  evidence["comparison"]=compact
 result=contract.step_result(step,status,evidence,note)
 return result,quotes

def cache(question,q,route,prior,now):
 if route!="natural" or FRESH.search(fold(question)) or not isinstance(prior,dict) or prior.get("research_query")!=q:return None
 prior_meta=prior.get(KEY)
 online=envelope(question,q,route)
 if not online or not isinstance(prior_meta,dict) or prior_meta.get("goal_sha")!=online["goal_sha"]:return None
 # The live plan and prior result must match exact fresh independent verification.
 previous,quotes=verify(online,prior)
 if (previous["status"]!="verified" and previous["evidence"]["comparison"]["state"]!="conflicting") or not quotes or previous!=prior_meta.get("verified_read"):return None
 times=[r.get("capture_ms") for r in previous["evidence"]["actual_reads"] if r["source"] in quotes]
 if not times or any(type(t) is not int or not 0<=now-t<=TTL_MS for t in times):return None
 # Cache only immediate, same exact ordinary question. Explicit refresh routes remain live.
 local=envelope(question,q,route,offline=True)
 result,_=verify(local,prior)
 copy={**prior,KEY:{"goal_sha":online["goal_sha"],"plan_sha":local["plan_sha"],"network":"none","verified_read":previous,"last_step":result}}
 out=["Korzystam lokalnie z poprzedniego potwierdzonego odczytu tego samego pytania. Nie wysłałem nowego zapytania ani nie pobierałem stron ponownie."]
 for n,v in quotes.items():
  row=prior["read_sources"][n-1]
  out.append(f"[S{n}] {row['url']}\n{capture_time053.label(row)}\n• „{v}”")
 out.append("To zachowane cytaty, nie nowe potwierdzenie prawdziwości lub aktualności. Jeśli chcesz aktualizację, poproś o ponowne odczytanie źródła.")
 data,_,report=synthesis.assess(prior,q,cached=True)
 copy[synthesis.KEY]=data
 return synthesis.attach("\n".join(out),report,data["state"],cached=True),copy

def run(question,q,route,prior=None,*,progress=None,preview=None,now=None):
 from turn_ceiling071 import permits,Effect,MESSAGE
 if not permits(Effect.PUBLIC_READ):return MESSAGE,None
 plan=envelope(question,q,route)
 if plan is None:return HOLD,None
 hit=cache(question,q,route,prior,capture_time053.now_ms() if now is None else now)
 if hit is not None:return hit
 research_stop059.begin();research_stop059.check();research_stop059.public_checkpoint068(q)
 # Existing source-reading, focused retry, bilingual and fallback tools remain
 # the sole network executor. No callback from model/data may expand scope.
 if progress:progress("Cel: potwierdzenie publicznego odczytu źródeł.")
 if route=="current":
  answer,anchor=current_research066.run(question,q,progress,preview)
 else:
  answer,links,sources=research_recovery065.run(question,q,progress=progress,preview=preview)
  anchor=research_more054.anchor(q,links,sources)
 research_stop059.check()
 step,_=verify(plan,anchor)
 anchor[KEY]={"goal_sha":plan["goal_sha"],"plan_sha":plan["plan_sha"],"network":"public_read","verified_read":step,"last_step":step}
 data,_,report=synthesis.assess(anchor,q,current=route=="current")
 anchor[synthesis.KEY]=data
 return synthesis.attach(answer,report,data["state"],current=route=="current"),anchor
