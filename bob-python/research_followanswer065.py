"""Natural follow-up to the immediate multi-domain research result.
Select exact supporting body passages without model, search or old conversation leakage.
"""
import re
from natural_chat import fold
import grounded_evidence,page_evidence,research_audit059,source_links053,public_web
import research_literal_phrase069 as literal
HOLD="Najpierw wykonaj publiczny research z odczytanymi źródłami. Nie zgaduję na podstawie tytułów ani wyników wyszukiwarki."
STOP={"powiedz","podaj","opisz","wyjasnij","wedlug","tych","zrodel","zrodla","odczytanych","przeczytanych","wynika","jaki","jaka","jakie","sa","ma","mam","ile","kiedy","gdzie","dlaczego","najwazniejsze","potwierdzone","informacje"}
def request(text,a):
 if not isinstance(text,str) or len(text)>200:return None
 t=fold(text).rstrip(" .!?")
 m=re.fullmatch(r"wedlug (?:tych|odczytanych|przeczytanych) zrodel[ ,:]+(.+)",t)
 if m:return literal.restore(m[1],text) or ""
 m=re.fullmatch(r"(.+) wedlug (?:tych|odczytanych|przeczytanych) zrodel",t)
 if m:return literal.restore(m[1],text) or ""
 # The existing direct-web grounded mode remains unchanged for a web anchor.
 if isinstance(a,dict) and a.get("kind")=="research":
  q=grounded_evidence.explicit_question(text)
  return (literal.restore(q,text) or "") if q is not None else None
 return None
def answer(a,q):
 if not isinstance(a,dict) or a.get("kind")!="research":return HOLD
 links=a.get("sources");rows=a.get("read_sources")
 if not isinstance(links,list) or not isinstance(rows,list) or len(links)!=len(rows) or not 1<=len(links)<=9:return HOLD
 verified=dict(source_links053.verified(a))
 if len(verified)!=len(links):return HOLD
 keys=page_evidence.local_keys(q)-STOP
 summary=fold(q).rstrip(" .!?")=="podsumuj najwazniejsze potwierdzone informacje"
 if len(keys)>page_evidence.MAX_QUERY_TERMS:return page_evidence.SHORTEN
 if not summary and not keys:return "Podaj konkretne pytanie dotyczące zachowanych źródeł."
 import research_table_rows069
 table_answer,_=research_table_rows069.report(a,q) if not summary else ("",[])
 candidates=[];seen=set()
 for i,row in enumerate(rows,1):
  key=public_web.validate(links[i-1])
  if key in seen:continue
  seen.add(key)
  passages=research_audit059.passages(row)
  if summary:
   ranked=[(set(),0,v) for v in research_audit059.quoted(row)[:1]]
  else:ranked=page_evidence.matches([v for v in passages if literal.permits(v,literal.constraints(q))],keys)
  # Keep one best full match per source; otherwise retain distinct actual
  # partial passages from that source.  A second paragraph can supply an
  # entirely different requested criterion, without claiming their union
  # is a single supporting statement.
  complete=[x for x in ranked if x[0]==keys]
  distinct={}
  for coverage,score,quote in (complete[:1] if complete else ranked):
   distinct.setdefault(frozenset(coverage),(i,coverage,score,quote))
  candidates.extend(distinct.values())
 if not candidates:return table_answer+"\nNie pobierałem stron ponownie." if table_answer else "Nie znalazłem pasującego tekstu w zapisanych fragmentach tych źródeł. Nie pobierałem stron ponownie."
 # Prefer complete per-source matches. When absent, maximize joint lexical coverage.
 full=[c for c in candidates if c[1]==keys] if not summary else candidates
 if full:
  chosen=sorted(full,key=lambda c:(-c[2],c[0]))[:4];coverage=set().union(*(c[1] for c in chosen))
 else:
  # Exact bounded set coverage: at most 8 request terms and 4 quotes.
  # Greedy top-hit or source-only ranking can omit an available criterion.
  best={(frozenset(),0):(0,[])}
  for c in candidates:
   for (covered,count),(score,selection) in list(best.items()):
    new=covered|c[1]
    if count==4 or new==covered:continue
    k=(new,count+1);value=(score+c[2],selection+[c])
    if k not in best or value[0]>best[k][0]:best[k]=value
  (coverage,_),(_,chosen)=max(best.items(),key=lambda x:(len(x[0][0]),-x[0][1],x[1][0]))
 out=["Zachowane fragmenty z bieżącego researchu, bez ponownego pobierania stron."]
 if summary:out.append("Najważniejsze wcześniej wskazane fragmenty, bez dopisywania faktów.")
 elif full:out.append("Poniższe fragmenty zawierają wszystkie hasła z pytania.")
 else:out.append(f"Żaden fragment nie zawiera wszystkich haseł; razem dopasowano {len(coverage)}/{len(keys)}. To nie jest pełna odpowiedź.")
 for i,_,_,quote in chosen:out.append(f"[S{i}] {links[i-1]}\n• „{quote}”")
 if table_answer:out.append(table_answer)
 out.append("To zachowane cytaty, nie automatyczna ocena prawdziwości ani kompletności.")
 return "\n".join(out)
