"""Portable bounded public evidence report, no new read/model/raw query/page."""
import re
import research_audit059 as audit,source_dates065,capture_time053,section_evidence066,research_synthesis068,goal_contract068 as contract,personal_memory,project_read
KEY="research_export_mode068"
# Exact public quote only; omit entire risky row rather than silently editing it.
PERSONAL=re.compile(r"(?i)(?:[\w.+-]+@[\w.-]+\.[a-z]{2,}|(?<!\d)(?:\+?48[ .-]?)?(?:\d[ .-]?){8}\d(?!\d)|\b(?:adres zamieszkania|numer(?:ze|u)? telefonu|dane osobowe|nr dowodu)\b)")
def safe(v):
 return isinstance(v,str) and not personal_memory.sensitive(v) and project_read.scrub(v)==v and not PERSONAL.search(v)
LABELS={"unknown":"Brak pełnego dopasowania w odczytanych cytatach.","contextual":"Dopasowanie wymaga nagłówka i cytatu; sam akapit nie rozstrzyga.","single":"Pełne dopasowanie tylko w jednej domenie.","shared":"Powtórzony tekst lub deklarowane wspólne pochodzenie; nie jest to niezależne potwierdzenie.","diverse":"Różne pasujące fragmenty; nie rozpoznano porównywalnego stwierdzenia.","agreement":"Rozpoznano zgodną dosłowną deklarację wartości, nie dowód prawdziwości.","conflicting":"Rozpoznano sprzeczne dosłowne wartości; nie rozstrzygnięto która jest prawdziwa."}
def report(a):
 rows=audit._sources(a)
 if not rows or any(not audit.quoted(row) for _,row,_ in rows):return None
 q=a.get("research_query");proof={}
 if isinstance(q,str) and safe(q) and len(rows)<=(9 if a.get('research_bundle') is True else 3):
  proof,_,_=research_synthesis068.assess(a,q)
 out=["Bob AI — raport odczytanych publicznych źródeł",f"Liczba potwierdzonych odczytów: {len(rows)}",f"Różne domeny: {len({host for host,_,_ in rows})}. Niezależność wydawców niepotwierdzona.","Raport zapisany lokalnie z ograniczonego zachowanego odczytu. Nie pobierałem stron ponownie."]
 if a.get("interrupted_public068") is True:out.append("Odczyt był przerwany; zapisano tylko ukończone źródła, nie pełną odpowiedź.")
 slots=a.get("direct_slots068")
 if isinstance(slots,list) and len(slots)==2 and any(isinstance(s,dict) and s.get("state")!="full" for s in slots):out.append("Porównanie wskazanych adresów było niepełne; brakujące adresy nie są źródłami.")
 state=proof.get("state")
 if state in LABELS:out.append("Ocena dostępnych dowodów: "+LABELS[state])
 comparison=proof.get("comparison",{});digests=comparison.get("quote_digests",[])
 for i,(_,row,parts) in enumerate(rows,1):
  dates=row.get("source_dates065") if isinstance(row.get("source_dates065"),dict) else {}
  out.extend(["",f"[S{i}] {row['url']}",capture_time053.label(row),"Deklarowana publikacja: "+source_dates065.label(dates.get("published")),"Deklarowana aktualizacja: "+source_dates065.label(dates.get("updated"))])
  heading=section_evidence066.saved_label(row)
  if heading and safe(heading):out.append(heading)
  citations=audit.quoted(row)[:2]
  for v in parts:
   if v not in citations and contract.digest(v) in digests:
    citations=(citations[:1]+[v])[:2];break
  for v in citations:
   out.append("• „"+v+"”" if safe(v) else "• Pominięto cytat mogący zawierać dane wrażliwe.")
 out.extend(["","Daty z metadanych to deklaracje stron. Czas odczytu nie potwierdza stanu aktualnego. Cytaty nie dowodzą prawdziwości, kompletności ani niezależności źródeł.","Zakres: do dwóch zapisanych cytatów na źródło, bez surowych stron i treści prywatnej rozmowy."])
 text="\n".join(out)+"\n"
 return text if len(text)<=18000 else None
