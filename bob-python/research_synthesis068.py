"""Conservative local synthesis from actual indexed passages of the current public research.
No new web request, source title/snippet, model claim, ranking of trust or truth.
"""
from collections import defaultdict
import goal_contract068 as contract
import research_coverage068
import public_web,page_evidence,research_audit059,research_checks059,research_numbers066,source_identity065
KEY="source_synthesis068"

def _identity(row):
 m=row.get("source_identity065")
 canonical=source_identity065.single(m,"canonical")
 publisher=source_identity065.single(m,"site_name")
 return (public_web.validate(canonical) if canonical else None,public_web.fold(publisher) if publisher else None)

def assess(anchor,q,*,current=False,cached=False):
 """Return bounded evidence, actual relevant quote map and explanatory text.
 Each passage is captured body and must meet all query terms/numeric constraints.
 """
 rows=research_audit059._sources(anchor)
 keys=page_evidence.local_keys(q);nums=research_numbers066.constraints(q)
 matches={};hosts={};identities={};groups=defaultdict(list)
 if rows and len(rows)<=(9 if anchor.get('research_bundle') is True else 3) and 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:
  for i,(host,row,parts) in enumerate(rows,1):
   full=list(dict.fromkeys(v for found,_,v in page_evidence.matches(parts,keys) if found==keys and research_numbers066.permits(v,nums)))[:3]
   if not full:continue
   matches[i]=full;hosts[i]=host;identities[i]=_identity(row)
   for v in full:
    m=research_checks059._measure(v) if research_checks059._quote(v) else None
    if m:groups[m[0]].append((i,v,m[1],m[2]))
 conflict=None;agreement=None
 for group in groups.values():
  for j,x in enumerate(group):
   for y in group[j+1:]:
    if x[2]!=y[2] and conflict is None:conflict=(x,y)
    elif x[2]==y[2] and x[0]!=y[0] and hosts[x[0]]!=hosts[y[0]] and x[1]!=y[1] and agreement is None:agreement=(x,y)
 repeated=[];related=[];distinct=[]
 for i,parts in matches.items():
  for j,other in matches.items():
   if j<=i:continue
   if set(parts)&set(other):repeated.append([i,j])
   a,b=identities[i],identities[j]
   shared=any(v is not None and v==b[k] for k,v in enumerate(a))
   if shared:related.append([i,j])
   if hosts[i]!=hosts[j] and not shared and set(parts).isdisjoint(other):distinct.append([i,j])
 proof=[{"source":i,"body_digest":contract.digest(v),"matched":len(v)} for i,v in matches.items()]
 coverage,coverage_report=research_coverage068.assess(rows,q)
 state=(("contextual" if coverage and coverage["contextual_sources"] else "unknown") if not matches else "conflicting" if conflict else "single" if len(set(hosts.values()))==1
        else "shared" if not distinct else "agreement" if agreement and [agreement[0][0],agreement[1][0]] in distinct else "diverse")
 timing="cached_not_current" if cached else "current_unconfirmed" if current else "fresh_capture_not_current_proof"
 data={"state":state,"time":timing,"full_sources":list(matches),"distinct_pairs":distinct,"repeated_pairs":repeated,"declared_related_pairs":related,"proof":proof}
 if coverage:data["coverage"]=coverage
 pair=conflict or (agreement if state=="agreement" else None)
 if pair:
  data["comparison"]={"sources":[x[0] for x in pair],"values":[x[3] for x in pair],"quote_digests":[contract.digest(x[1]) for x in pair]}
 labels={"contextual":"Znalazłem pasujące fragmenty po uwzględnieniu powiązanego nagłówka sekcji. Sam akapit nie rozstrzyga całego pytania.",
         "unknown":"Nie odnalazłem pełnego dopasowania w odczytanych cytatach.",
         "single":"Pełne dopasowanie pochodzi z jednej domeny. Nie mam drugiego odczytu do porównania.",
         "shared":"Kilka domen, ale powtórzony tekst lub deklarowane wspólne pochodzenie. Nie liczę tego jako niezależne potwierdzenie.",
         "diverse":"Różne pasujące fragmenty z różnych domen; nie rozpoznałem porównywalnego stwierdzenia, więc nie rozstrzygam zgodności.",
         "agreement":"Dwie różne witryny podają tę samą wartość w tym samym dosłownym opisie. To zgodna deklaracja, niezależność wydawców niepotwierdzona.",
         "conflicting":"Odczytane deklaracje zawierają różne wartości w tym samym dosłownym opisie. Nie rozstrzygam, która jest prawdziwa."}
 import research_table_rows069
 tabular,table_proof=research_table_rows069.report(anchor,q)
 if table_proof:data["table_rows069"]=table_proof
 out=["Ocena dostępnych dowodów: "+("Zachowałem dopasowane wiersze tabeli, a nie pełny cytat z akapitu." if table_proof and not matches else labels[state])]
 if tabular:out.append(tabular)
 if matches:out.append("Pełne dopasowania: "+", ".join(f"[S{i}]" for i in matches)+".")
 if coverage_report:out.append(coverage_report)
 if repeated:out.append("Powtórzony tekst: "+", ".join(f"[S{i}] i [S{j}]" for i,j in repeated)+".")
 if related:out.append("Sygnał wspólnego pochodzenia z deklaracji metadanych: "+", ".join(f"[S{i}] i [S{j}]" for i,j in related)+".")
 if pair:
  for i,v,_,number in pair:out.append(f"[S{i}] {number}: „{v}”")
 if cached:out.append("To zapisany odczyt, nie sprawdzenie bieżącego stanu.")
 elif current:out.append("Odczyt przeprowadzono teraz, ale nie potwierdza to stanu aktualnego.")
 else:out.append("Czas odczytu nie potwierdza aktualności ani prawdziwości treści.")
 return data,{i:v[0] for i,v in matches.items()},"\n".join(out)

def attach(answer,report,state,*,current=False,cached=False):
 # An ordinary single-domain answer already says why independent
 # comparison is missing. Avoid redundant boilerplate unless current.
 if state=="single" and not current and not cached and "Dopasowanie z kontekstem sekcji" not in report:return answer
 marker="\nŹródła odczytane przez Boba:"
 parts=answer.split(marker,1)
 out=parts[0]+"\n\n"+report
 return out+(marker+parts[1] if len(parts)==2 else "")
