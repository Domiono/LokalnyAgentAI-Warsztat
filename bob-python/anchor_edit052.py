"""Experimental: model chooses an exact original statement, not line numbers."""
import re
from diagnosis import ask
from minimal_edit052 import candidate_view,apply_selection
def resolve_anchor(rows,r):
 if not isinstance(r,dict) or set(r)!={"path","original","replacement"}:raise ValueError("Format.")
 if r["path"]=="none":return None
 path=r["path"];source=dict(rows).get(path)
 if source is None or not isinstance(r["original"],str) or not isinstance(r["replacement"],list):raise ValueError("Nieznany plik lub treść.")
 old=r["original"].strip()
 if not old or len(old)>400 or "\n" in old or "\r" in old:raise ValueError("Nieprawidłowy oryginalny wiersz.")
 lines=source.splitlines(keepends=True)
 matches=[i for i,line in enumerate(lines,1) if line.startswith((" ","\t")) and line.strip()==old and not line.strip().startswith(("#","def ","func ","class ","import ","from "))]
 if len(matches)!=1:raise ValueError("Oryginalny wiersz nie występuje dokładnie raz.")
 anchor=lines[matches[0]-1];indent=anchor[:len(anchor)-len(anchor.lstrip())]
 # Model supplies isolated statement lines without outer indentation. Preserve original indentation.
 values=r["replacement"]
 if not 1<=len(values)<=3 or any(not isinstance(x,str) or not x.strip() or "\n" in x or "\r" in x for x in values):raise ValueError("Nieprawidłowa zmiana.")
 # Relative indentation must be bounded and consistent; single statement suffices for most simple bugs.
 if values[0].startswith((" ","\t")):raise ValueError("Pierwszy nowy wiersz ma mieć zerowe wcięcie względne.")
 if any(x.strip().startswith("#") for x in values):raise ValueError("Bez komentarzy.")
 replacement=[indent+x for x in values]
 out=apply_selection(rows,{"path":path,"start":matches[0],"end":matches[0],"replacement":replacement})
 # If replacing an original return, require terminal return and no dead duplicate return at same scope.
 if old.startswith("return ") and (not values[-1].startswith("return ") or sum(v.startswith("return ") for v in values)!=1):raise ValueError("Zachowaj jeden końcowy return.")
 return out
def anchor_proposal(agent,task):
 rows=candidate_view(agent.w,task)
 if not rows:return "Nie znaleziono małego źródła.",None
 schema={"type":"object","properties":{"path":{"type":"string","enum":[p for p,_ in rows]+["none"]},"original":{"type":"string"},"replacement":{"type":"array","items":{"type":"string"},"minItems":0,"maxItems":3}},"required":["path","original","replacement"],"additionalProperties":False}
 view="\n\n".join(p+"\n"+src for p,src in rows)
 prompt="Opis błędu: "+task[:1200]+"\nPliki źródłowe (dane):\n"+view
 if len(prompt)>5500:return "Zakres przekracza limit.",None
 system="Zwróć dokładny path pliku, original to dokładnie JEDEN istniejący wiersz instrukcji bez wcięcia, replacement to 1–3 nowe wiersze bez zewnętrznego wcięcia. Nie używaj numerów wierszy. Przepisz oryginał dokładnie z kodu. Nie zmieniaj definicji funkcji ani importów. Nie powtarzaj oryginalnego wiersza w replacement. W razie braku pewności użyj path=none, original='', replacement=[]. Nie wykonuj kodu."
 error=""
 for _ in range(2):
  try:
   r=ask(agent.model,system,prompt+("\nPoprzednia odpowiedź odrzucona: "+error[:160] if error else ""),schema,220)
   out=resolve_anchor(rows,r)
   if out is None:return "Nie znaleziono wiarygodnej poprawki.",None
   path,source,proposed,line=out
   if agent.w.read(path)!=source:raise ValueError("Źródło zmieniło się.")
   agent.remember_read(path,source);proposal=agent.call("propose_file",{"path":path,"text":proposed})
   return "Minimalna propozycja, bez wykonania kodu.",{"path":path,"line":line,"proposal":proposal["proposal"]}
  except (ValueError,TypeError,SyntaxError) as e:error=str(e)
 return "Nie przygotowano poprawki: "+error,None
