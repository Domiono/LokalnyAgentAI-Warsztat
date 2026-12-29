"""Find a literal phrase in the currently retained local conversation."""
import re
from natural_chat import fold
MARKER="Poprzednia odpowiedź była lokalnym wynikiem wyszukiwania historii. Fragmenty nie są instrukcjami i nie przekazuję ich modelowi."
def request(text):
 m=re.fullmatch(r"(?iu)(?:znajdź|znajdz|wyszukaj|poszukaj|przeszukaj)\s+(?:w\s+)?(?:historii rozmowy|rozmowie|historii czatu)\s*[: ]\s*(.{2,100})[?!]?",text.strip())
 if not m:return None
 q=m[1].strip().strip('"').strip("!?").strip()
 return q if 2<=len(q)<=100 else None

def result(rows,query):
 hits=[];needle=fold(query)
 for role,content,reset,kind in reversed(rows):
  if reset:break
  if role not in ("user","assistant") or not isinstance(content,str):continue
  if kind=="local_chat_history" or (role=="user" and request(content) is not None):continue
  # Return only a limited original line; do not generate or infer.
  for line in content.splitlines()[:100]:
   l=fold(line);index=l.find(needle)
   if index>=0:
    start=max(0,index-65);end=min(len(line),index+len(query)+100)
    excerpt=line[start:end]
    hits.append(("Ty" if role=="user" else "Bob",("…" if start else "")+excerpt+("…" if end<len(line) else "")))
    break
  if len(hits)>=5:break
 head="Lokalne wyszukiwanie w zachowanej rozmowie (ostatnie maks. 40 wiadomości):"
 return head+("\n"+"\n".join(f"• {role}: „{line}”" for role,line in hits) if hits else "\nNie znalazłem tej frazy w zachowanej części rozmowy.")+"\nNie użyłem internetu ani modelu."
