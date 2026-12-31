"""One bounded public comparison of two subjects and two explicit criteria."""
import re
from natural_chat import fold
import research_pair062 as pair,research_stop059,public_web
HOLD="Podaj dwa publiczne tematy oraz dwa różne kryteria: licencja, cena albo wymagania sprzętowe. Nie wysyłam prywatnego kontekstu."
FACETS={"licencji":"licencji","licencja":"licencji","ceny":"ceny","cena":"ceny","kosztow":"ceny","wymagan sprzetowych":"wymagan sprzetowych","wymagania sprzetowe":"wymagan sprzetowych"}
def request(t):
 if not isinstance(t,str) or len(t)>240:return None
 match=pair.PAT.fullmatch(t.strip().rstrip(" .!?"))
 if not match:return None
 f=fold(match[3]);bits=re.split(r"\s+(?:i|oraz)\s+",f)
 if len(bits)!=2 or not any(x in FACETS for x in bits):return None
 a,b=pair.safe(match[1].strip()),pair.safe(match[2].strip())
 f,g=(FACETS.get(x) for x in bits)
 if not a or not b or fold(a)==fold(b) or not f or not g or f==g:return ()
 return a,b,f,g
def run(spec,progress=None,preview=None):
 if not spec:return HOLD,None
 a,b,f,g=spec;links=[];rows=[];out=[f"Porównanie: {a} i {b}, dwa kryteria."];complete=0
 for criterion in (f,g):
  research_stop059.check()
  if progress:progress("Sprawdzam kryterium: "+criterion)
  _,result=pair.run((a,b,criterion),progress=progress,preview=preview)
  research_stop059.check()
  out.append("\nKryterium: "+criterion)
  counts=[0,0]
  if result:
   for url,row in zip(result["sources"],result["read_sources"]):
    if row.get("url")!=url or row.get("research_pair_side063") not in (0,1):continue
    try:public_web.validate(url)
    except (ValueError,TypeError):continue
    side=row["research_pair_side063"];data=dict(row);data["research_multi_facet063"]=criterion
    links.append(url);rows.append(data);counts[side]+=1
    out.append(f"{(a,b)[side]} [S{len(links)}] {url}\n• „{row['excerpts'][0]}”")
  for i,t in enumerate((a,b)):
   if not counts[i]:out.append(t+": brak potwierdzonego odczytu dla tego kryterium.")
  complete+=sum(c>0 for c in counts)
 out.append(f"Potwierdzone pola porównania: {complete}/4. Nie zgaduję brakujących danych; powtarzający się adres nie jest niezależnym źródłem.")
 return "\n".join(out),({"kind":"research","sources":links,"read_sources":rows,"research_bundle":True,"research_multi063":True,"research_multi_topics063":[a,b],"research_multi_facets063":[f,g]} if links else None)
