"""Recognize explicit natural current public questions missing from general routing."""
import re
import public_web,research,web_search,research_more054,source_dates065,research_refine061
from natural_chat import fold
# Only temporal questions with an explicit subject, never a bare "what now".
WRAPPERS=(
 r"co (?:sie )?(?:teraz|obecnie|aktualnie|dzis|dzisiaj) dzieje (?:w|z|na) (.+)",
 r"co nowego (?:w|z|na|o) (.+)",
 r"jak (?:obecnie|teraz|aktualnie|dzisiaj|dzis) wyglada (.+)",
 r"jak wyglada (?:obecnie|teraz|aktualnie|dzisiaj|dzis) (.+)",
)
STATUS_AFTER=re.compile(r"czy (.+?) (?:nadal|wciaz|jeszcze|obecnie|aktualnie) (dziala|obowiazuje|istnieje|jest otwart[eya]|jest dostepn[eya]|jest aktywn[eya]|funkcjonuje)")
STATUS_BEFORE=re.compile(r"czy (?:nadal|wciaz|jeszcze|obecnie|aktualnie) (dziala|obowiazuje|istnieje|jest otwart[eya]|jest dostepn[eya]|jest aktywn[eya]|funkcjonuje) (.+)")
PRIVATE=re.compile(r"\b(?:moj\w*|twoj\w*|nasz\w*|mnie|mam|bob|lokalnyagentai|projekt\w*|plik\w*|konto\w*|prywatn\w*|hasl\w*|token\w*|pesel\w*|dane|adres\w*|telefon\w*|kod|skrypt\w*|funkcj\w*|tutaj|ten|ta|to|tam|tego|niej|nim|niego|nie|bez)\b")
def request(text):
 if not isinstance(text,str) or len(text)>200:return None
 t=fold(text).strip().rstrip(" .!?")
 # Existing specialised, stable-knowledge and explicit site routes untouched.
 if research.query(text) is not None or public_web.domains(text):return None
 topic=None
 for pattern in WRAPPERS:
  m=re.fullmatch(pattern,t)
  if m:topic=m[1];break
 if topic is None:
  m=STATUS_AFTER.fullmatch(t)
  if m:topic=m[1]+" "+m[2]
  else:
   m=STATUS_BEFORE.fullmatch(t)
   if m:topic=m[2]+" "+m[1]
 if topic is None:return None
 if PRIVATE.search(topic) or not re.fullmatch(r"[a-z0-9 .()+_-]+",topic):return None
 keys=research._terms(topic)
 if not 2<=len(keys)<=8:return None
 return research_refine061.safe(topic)
def run(text,q,progress=None,preview=None):
 # Freshness hint applies only to provider query, never to body matching.
 target=q+(" aktualnosci" if not fold(text).startswith("czy ") else " aktualny stan")
 answer,links,sources=research.run(text,q,search=lambda _:web_search.search(target),progress=progress,preview=preview,prefer_full=True,freshness=True)
 anchor=research_more054.anchor(q,links,sources)
 headline="To pytanie dotyczy bieżącej sytuacji. Sprawdziłem publiczne wyniki; data odczytu nie potwierdza aktualności zdarzeń."
 if not links:return "To pytanie dotyczy bieżącej sytuacji. Nie potwierdziłem aktualnych informacji.\n"+answer,anchor
 dates=source_dates065.answer(anchor,0)
 # Insert before trailing source list, preserving existing UI source links.
 marker="\nŹródła odczytane przez Boba:"
 parts=answer.split(marker,1)
 out=headline+"\n"+parts[0]+"\n"+dates+"\nNie potwierdzam, że znalezione informacje są najnowsze ani że stan nadal obowiązuje."
 if len(parts)==2:out+=marker+parts[1]
 return out,anchor
