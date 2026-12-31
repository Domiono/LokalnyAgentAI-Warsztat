"""Verify a user-supplied claim against the already-read numbered sources.
Preserve source ordinals, literal opposing statements and capture provenance.
Never search again or infer truth from a lexical match.
"""
import re
from natural_chat import fold
import research_claim065 as claim,research_audit059 as audit,page_evidence,capture_time053,source_dates065
HOLD="Podaj pojedyncze publiczne stwierdzenie, np. „Czy te źródła potwierdzają, że Silnik Alfa obsługuje format XYZ?”. Weryfikuję zapisane odczyty, nie wysyłam danych."
NO_SOURCE="Najpierw wykonaj publiczny research z potwierdzonymi odczytami. Nie zgaduję na podstawie samych wyników wyszukiwarki."
PREFIXES=(r"czy (?:te |odczytane |zapisane )?zrodla (?:potwierdzaja|sa zgodne co do tego|zgadzaja sie co do tego)[, ]+ze",r"(?:sprawdz|zweryfikuj) w (?:odczytanych|zapisanych) zrodlach[, ]+czy",r"(?:sprawdz|zweryfikuj) sprzecznosci w zrodlach\s*:")
# Match folded prefix, but retain original statement and diacritics separately.
def request(text):
 if not isinstance(text,str):return None
 t=text.strip();plain=fold(t)
 for pattern in PREFIXES:
  m=re.match("^(?:"+pattern+r")\s+",plain)
  if m:
   if len(t)>240:return ()
   # Fold preserves character count for ordinary Polish precomposed letters.
   # Parse original with a separate exact prefix, never assume folded indices
   # when normalization might change length (combining characters etc.).
   if len(plain)!=len(t.lower()):return ()
   parsed=claim.request("Sprawdź w internecie, czy "+t[m.end():])
   return parsed or ()
 return None
def polarity(value,statement,index):
 direct=claim.classify(value,statement,index)
 if direct:return direct
 # In Polish negation the noun after the verb often changes to genitive:
 # format -> formatu. Allow ONLY one short case suffix on that immediate
 # object noun, keeping every subject/verb/other word exact and ordered.
 line=fold(value).removesuffix(".").strip();wanted=fold(statement).split()
 if not re.fullmatch(r"[a-z0-9 -]+",line) or value.strip().endswith("...") or index+1>=len(wanted):return None
 expected=wanted[:index]+["nie"]+wanted[index:];words=line.split();at=index+2
 if len(words)!=len(expected) or words[:at]!=expected[:at] or words[at+1:]!=expected[at+1:]:return None
 noun=expected[at]
 if not re.fullmatch(r"[a-z]{5,}",noun) or words[at] not in (noun+"u",noun+"a"):return None
 return "no"
def report(a,spec):
 if not spec:return HOLD,False
 sources=audit._sources(a)
 if not sources:return NO_SOURCE,False
 statement,index=spec;keys=page_evidence.local_keys(statement)
 out=["Weryfikacja zapisanego stwierdzenia: "+statement+".","Tylko bieżące odczyty źródeł; bez ponownego pobierania stron."]
 counts=[0,0,0,0];hosts=set()
 for n,(host,row,parts) in enumerate(sources,1):
  found={}
  for v in parts:
   status=polarity(v,statement,index)
   if status and status not in found:found[status]=v
  if found:
   hosts.add(host)
   if len(found)==2:i=2;label="sprzeczne deklaracje w jednym odczycie"
   elif "yes" in found:i=0;label="dosłownie zgodna deklaracja"
   else:i=1;label="dosłownie przeciwna deklaracja"
   values=[found[x] for x in ("yes","no") if x in found]
  else:
   i=3;label="brak jednoznacznego stwierdzenia"
   values=[v for matched,_,v in page_evidence.matches(parts,keys) if matched==keys][:1]
   if values:label+="; pasujące słowa nie rozstrzygają"
  counts[i]+=1
  dates=row.get("source_dates065") if isinstance(row.get("source_dates065"),dict) else {}
  out.extend([f"[S{n}] {row['url']} — {label}",capture_time053.label(row),"Deklarowana publikacja: "+source_dates065.label(dates.get("published")),"Deklarowana aktualizacja: "+source_dates065.label(dates.get("updated"))])
  out.extend("• „"+v+"”" for v in values)
 out.append(f"Odczyty: zgodne {counts[0]}, przeciwne {counts[1]}, wewnętrznie sprzeczne {counts[2]}, nierozstrzygające {counts[3]}.")
 if counts[2] or counts[0] and counts[1]:out.append("Odczytane deklaracje są sprzeczne. Nie rozstrzygam, która jest prawdziwa.")
 elif counts[0] or counts[1]:out.append("Znalazłem deklaracje tylko w jednym kierunku. Nie dowodzi to prawdziwości ani kompletności odpowiedzi.")
 else:out.append("Nie znalazłem jednoznacznego potwierdzenia ani zaprzeczenia. Nie zgaduję.")
 out.append("Różne domeny z dosłowną deklaracją: "+str(len(hosts))+"; niezależność wydawców niepotwierdzona. Daty z metadanych to deklaracje, nie weryfikacja aktualności.")
 return "\n".join(out)+"\n",True
def saved_report(a):
 if not isinstance(a,dict) or not isinstance(a.get("verification_claim066"),str):return None
 statement=a["verification_claim066"]
 spec=claim.request("Sprawdź w internecie, czy "+statement)
 if not spec:return None
 text,valid=report(a,spec)
 return text if valid and len(text)<=12000 else None
def run(a,spec):
 text,valid=report(a,spec)
 if not valid:return text,None
 return text+"Zapisz lokalny raport TXT przy wiadomości.",{**a,"verification_claim066":spec[0],"research_export":True}
