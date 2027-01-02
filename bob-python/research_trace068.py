"""Local evidence cursor for ordinary follow-ups to the immediately displayed research.
No new web search, page read, or model context. Explicit current/refresh routes untouched.
"""
import re
from decimal import Decimal
from natural_chat import fold
import goal_contract068 as contract
import research_audit059 as audit,research_checks059 as checks,research_measure067 as measure,research_synthesis068 as synthesis,capture_time053,source_dates065
KEY="evidence_trace068"
HOLD="Nie potwierdziłem tej liczby w pokazanych, zachowanych cytatach. Podaj konkretną wartość z jednostką lub numer źródła; nie pobierałem stron ponownie."
NONE="Nie ma potwierdzonego odczytu źródła w bieżącym zestawieniu. Nie zgaduję i nie pobierałem stron ponownie."
NUMBER_ASK={"skad ta liczba","a skad ta liczba","skad ta wartosc","a skad ta wartosc","skad sie wziela ta liczba","a skad sie wziela ta liczba","skad sie wziela ta wartosc","skad wziales ta liczbe","a skad wziales ta liczbe","skad masz ta liczbe"}
CERTAINTY={"co jest pewne","a co jest pewne","co na pewno wiadomo","a co na pewno wiadomo","co z tego jest potwierdzone","ktore informacje sa potwierdzone"}
ORDINALS=("pierwsze","drugie","trzecie","czwarte","piate","szoste","siodme","osme","dziewiate")
def _value(text):
 if not isinstance(text,str) or len(text)>50:return None
 t=re.sub(r"(?iu)^(?:ta|to|tę)\s+","",text.strip()).strip(" ?!.")
 m=checks._MEASURE.fullmatch(t)
 if not m:m=re.fullmatch(r"([0-9]{1,12}(?:[.,][0-9]{1,6})?) ?(mm|cm|m|kg|g|kW|W|s|min|h|sekund|sekundy|minut|minuty|godzin|godziny)",t)
 if not m:return None
 n,u=m.groups()
 return format(Decimal(n.replace(",","." )).normalize(),"f"),u

def request(text,a):
 if not isinstance(a,dict) or a.get("kind")!="research" or not isinstance(text,str) or len(text)>140:return None
 raw=text.strip();t=fold(raw).rstrip(" .!?")
 if t in NUMBER_ASK:return "number",None
 if t in CERTAINTY:return "certain",None
 import research_basis069
 if t in research_basis069.ASK:return "basis",None
 m=re.fullmatch(r"(?iu)(?:a\s+)?sk[ąa]d(?:\s+(?:jest|masz|wzi[ąa][łl]e[śs]))?\s+(.+)",raw)
 if m:
  v=_value(m[1])
  if v:return "number",v
 m=re.fullmatch(r"(?:(?:a|to|teraz) )?(?:(?:sprawdz|pokaz|przejrzyj|co podaje) (?:(?:jeszcze|to|te) )*)?("+"|".join(ORDINALS)+r") zrodlo",t)
 if m:return "source",ORDINALS.index(m[1])+1
 if isinstance(a.get(KEY),dict) and (v:=_value(raw)):return "choice",v
 return None

def _measure(v):
 m=checks._measure(v) if checks._quote(v) else None
 if m:return format(m[1].normalize(),"f"),m[0][1]
 vals=set()
 for name in measure.METRICS:
  x=measure.extract(v,name)
  if x:vals.add((format(x[0].normalize(),"f"),{"kw":"kW","w":"W"}.get(x[1],x[1])))
 return next(iter(vals)) if len(vals)==1 else None

def _source_scope(a):
 return audit._sources(a)

def _proof(i,row,quote):
 return {"source":i,"url":row["url"],"quote_digest":contract.digest(quote),"value":list(_measure(quote))}
def _visible(a,previous):
 if not isinstance(previous,str) or not previous or len(previous)>20000:return []
 out=[]
 for i,(_,row,parts) in enumerate(_source_scope(a),1):
  if f"[S{i}]" not in previous:continue
  for v in parts:
   if v in previous and _measure(v):
    out.append((_proof(i,row,v),v,row))
    if len(out)>=12:return out
 return out
def _restore(a,previous):
 c=a.get(KEY)
 if not isinstance(c,dict) or set(c)!={"prompt_sha","proof"} or not isinstance(previous,str) or c["prompt_sha"]!=contract.digest(previous):return None
 stored=c["proof"];sources=_source_scope(a)
 if not isinstance(stored,list) or not 1<=len(stored)<=12:return None
 out=[]
 for item in stored:
  if not isinstance(item,dict) or set(item)!={"source","url","quote_digest","value"} or type(item["source"]) is not int or not 1<=item["source"]<=len(sources):return None
  i=item["source"];_,row,parts=sources[i-1]
  if row["url"]!=item["url"]:return None
  v=next((v for v in parts if _measure(v) and contract.digest(v)==item["quote_digest"] and _proof(i,row,v)==item),None)
  if v is None:return None
  out.append((item,v,row))
 return out

def _clear(a):
 return {k:v for k,v in a.items() if k!=KEY}
def _quote_line(i,v,row):
 dates=row.get("source_dates065") if isinstance(row.get("source_dates065"),dict) else {}
 line=f"[S{i}] {row['url']}\n{capture_time053.label(row)}\n• „{v}”"
 if dates:
  line+="\nPublikacja: "+source_dates065.label(dates.get("published"))+"; aktualizacja: "+source_dates065.label(dates.get("updated"))+"."
 return line

def _choice(a,items):
 by={}
 for p,_,_ in items:
  by.setdefault(tuple(p["value"]),set()).add(p["source"])
 variants=[" ".join(k)+" "+", ".join(f"[S{i}]" for i in sorted(ids)) for k,ids in by.items()]
 answer="W poprzedniej odpowiedzi jest kilka wartości. Którą chcesz sprawdzić? Podaj liczbę z jednostką: "+ " lub ".join(variants)+". Nie pobierałem stron ponownie."
 return answer,{**_clear(a),KEY:{"prompt_sha":contract.digest(answer),"proof":[p for p,_,_ in items]}}

def _derived(a,previous,selected):
 if not isinstance(previous,str) or not a.get("natural_matrix066"):return None
 for name in measure.METRICS:
  value=measure.answer(a,name)
  if value==measure.HOLD or previous!=value:continue
  # The exact prior computed answer has been independently recomputed.
  # Generic followup refers to the result explicitly labeled Różnica.
  line=next((x for x in value.splitlines() if x.startswith("Różnica (")),None)
  if not line:return None
  m=re.search(r":\s*([0-9]+(?:[.,][0-9]+)?\s+\S+)\.",line)
  diff=_value(m[1]) if m else None
  sources=_source_scope(a)
  if selected is not None and selected!=diff:
   # Exact source-labelled input lines from the independently reproduced result.
   for ln in value.splitlines():
    z=re.fullmatch(r".+?: (.+) \[S([1-9])\]",ln)
    if not z or _value(z[1])!=selected:continue
    i=int(z[2])
    if not 1<=i<=len(sources):continue
    _,row,_=sources[i-1]
    matches=[v for v in audit.quoted(row) if _measure(v)==selected]
    if matches:return "To wartość wejściowa powyższego obliczenia, odczytana z cytatu:\n"+"\n".join(_quote_line(i,v,row) for v in matches)+"\nNie pobierałem stron ponownie.",_clear(a)
   return None
  out=["To różnica obliczona lokalnie z dwóch zapisanych wartości, nie liczba zmierzona ani skopiowana z jednej strony.",value]
  ids=list(dict.fromkeys(int(n) for n in re.findall(r"\[S([1-9])\]",value)))
  for i in ids:
   if 1<=i<=len(sources):
    _,row,_=sources[i-1]
    out.extend(_quote_line(i,v,row) for v in audit.quoted(row)[:2])
  out.append("Nie pobierałem stron ponownie.")
  return "\n".join(out),_clear(a)
 return None

def run(a,previous,spec):
 kind,value=spec
 sources=_source_scope(a)
 if not sources:return NONE,_clear(a)
 if kind=="basis":
  import research_basis069
  d=_derived(a,previous,None)
  if d:return d
  return research_basis069.answer(a,previous,_quote_line),_clear(a)
 if kind=="source":
  if not 1<=value<=len(sources):return NONE,_clear(a)
  _,row,parts=sources[value-1]
  quoted=audit.quoted(row)
  if not quoted:return NONE,_clear(a)
  # Show actual originally cited body; augment only previously visible indexed body.
  visible=list(dict.fromkeys(quoted+[v for v in parts if isinstance(previous,str) and v in previous]))[:3]
  out=[f"Sprawdzam lokalnie zachowany odczyt źródła S{value}."]
  out.extend(_quote_line(value,v,row) for v in visible)
  out.append("Nie pobierałem strony ponownie; to poprzedni odczyt. Aby odczytać ją na nowo, napisz „Odśwież źródło S"+str(value)+"”.")
  return "\n".join(out),_clear(a)
 if kind=="certain":
  ids=[i for i,(_,r,_) in enumerate(sources,1) if audit.quoted(r)]
  if not ids:return NONE,_clear(a)
  out=["Mogę potwierdzić, że Bob zapisał rzeczywiste odczyty "+", ".join(f"[S{i}]" for i in ids)+". To potwierdzenie odczytu, nie automatycznie prawdziwości twierdzeń."]
  q=a.get("research_query")
  if isinstance(q,str) and q:
   _,_,report=synthesis.assess(a,q,cached=True)
   out.append(report)
  else:out.append(audit._review(sources))
  # Carry only exact quotes already attributed to this immediate answer.
  # A subsequent provenance question can inspect them without guessing an older context.
  import research_basis069
  shown=research_basis069.visible(a,previous)
  if shown:
   out.append("Dokładnie cytowane wcześniej fragmenty (nie nowe potwierdzenie):")
   out.extend(_quote_line(i,v,row) for i,v,row in shown[:6])
  out.append("Nie pobierałem stron ponownie.")
  return "\n".join(out),_clear(a)
 if kind=="number":
  d=_derived(a,previous,value)
  if d:return d
  items=_restore(a,previous) if KEY in a else _visible(a,previous)
 else:
  items=_restore(a,previous)
  if items is None:return HOLD,_clear(a)
 if not items:return HOLD,_clear(a)
 values=set(tuple(p["value"]) for p,_,_ in items)
 if value is None and len(values)>1:return _choice(a,items)
 if value is None:value=next(iter(values))
 selected=[(p,v,r) for p,v,r in items if tuple(p["value"])==value]
 if not selected:return _choice(a,items) if kind=="choice" or KEY in a else (HOLD,_clear(a))
 out=["Wartość "+" ".join(value)+" pochodzi z następujących zapisanych fragmentów rzeczywiście odczytanych stron:"]
 out.extend(_quote_line(p["source"],v,r) for p,v,r in selected)
 out.append("To deklaracja w cytacie, nie nowy pomiar ani potwierdzenie prawdziwości. Nie pobierałem stron ponownie.")
 return "\n".join(out),_clear(a)

def handle(chat,text,a):
 spec=request(text,a)
 if spec is None:return None
 # Actual immediately displayed answer, never the redacted model history.
 row=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
 previous=row[1] if row and row[0]=="assistant" and not row[2] else ""
 answer,kept=run(a,previous,spec)
 chat.add("user",text)
 return chat.result(answer,anchor=kept)
