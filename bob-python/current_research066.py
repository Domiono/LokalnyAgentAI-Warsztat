"""Recognize explicit natural current public questions missing from general routing."""
import re
import public_web,research,web_search,research_more054,source_dates065,research_refine061
from natural_chat import fold
# Only temporal questions with an explicit subject, never a bare "what now".
WRAPPERS=(
 r"co (?:sie )?(?:teraz|obecnie|aktualnie|dzis|dzisiaj) dzieje (?:sie )?(?:w|z|na) (.+)",
 r"co nowego (?:w|z|na|o) (.+)",
 r"jak (?:obecnie|teraz|aktualnie|dzisiaj|dzis) wyglada (.+)",
 r"jak wyglada (?:obecnie|teraz|aktualnie|dzisiaj|dzis) (.+)",
)
STATUS_AFTER=re.compile(r"czy (.+?) (?:nadal|wciaz|jeszcze|obecnie|aktualnie) (dziala|obowiazuje|istnieje|jest otwart[eya]|jest dostepn[eya]|jest aktywn[eya]|funkcjonuje)")
STATUS_BEFORE=re.compile(r"czy (?:nadal|wciaz|jeszcze|obecnie|aktualnie) (dziala|obowiazuje|istnieje|jest otwart[eya]|jest dostepn[eya]|jest aktywn[eya]|funkcjonuje) (.+)")
PRIVATE=re.compile(r"\b(?:moj\w*|twoj\w*|nasz\w*|mnie|mam|bob|lokalnyagentai|projekt\w*|plik\w*|konto\w*|prywatn\w*|hasl\w*|token\w*|pesel\w*|dane|adres\w*|telefon\w*|kod|skrypt\w*|funkcj\w*|tutaj|ten|ta|to|tam|tego|niej|nim|niego|nie|bez)\b")
# Reuse the established natural-question extractor. A current qualifier at
# its boundary is an explicit recency request, not part of factual body terms.
_TIME=r"(?:teraz|obecnie|aktualnie|dzis|dzisiaj|aktualn(?:y|a|e|ego|ej|ych)|obecn(?:y|a|e|ego|ej|ych)|najnowsz(?:y|a|e|ego|ej|ych))"
_HEAD=re.compile(r"^(?:(?:jest|sa) )?"+_TIME+r" +")
_TAIL=re.compile(r" +(?:teraz|obecnie|aktualnie|dzis|dzisiaj)$")
def natural_current(text,general):
 if not general:return None
 topic=_HEAD.sub("",general,count=1)
 topic=_TAIL.sub("",topic,count=1)
 if topic==general:return None
 # The existing natural extractor strips 'ile kosztuje'; retain the
 # user's asked criterion rather than searching only the named product.
 t=fold(text).strip()
 if re.match(r"^(?:co to(?: jest)?|czym jest|kim jest|jak dziala)\b",t):return None
 if re.match(r"^ile (?:(?:teraz|obecnie|aktualnie|dzis|dzisiaj) )?kosztuje\b",t):topic="cena "+re.sub(r"^kosztuje +","",topic,count=1)
 elif re.match(r"^ile wynosi\b",t):pass
 # Avoid using the same marker for unrelated public prose/creative requests.
 if PRIVATE.search(topic) or not re.fullmatch(r"[a-z0-9 .()+_-]+",topic):return None
 keys=research._terms(topic)
 if not 2<=len(keys)<=8:return None
 return research_refine061.safe(topic)
def request(text):
 if not isinstance(text,str) or len(text)>200:return None
 t=fold(text).strip().rstrip(" .!?")
 # Existing specialised, stable-knowledge and explicit site routes untouched.
 if public_web.domains(text):return None
 general=research.query(text)
 if general is not None:return natural_current(text,general)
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
 # Keep conditional price arithmetic available for explicit temporal price.
 if q.startswith("cena ") and links:
  import research_pair062
  topic=research_pair062.safe(q[5:])
  if topic:anchor.update(research_topic061=topic,adaptive_criterion064="price")
 headline="To pytanie dotyczy bieżącej sytuacji. Sprawdziłem publiczne wyniki; data odczytu nie potwierdza aktualności zdarzeń."
 if not links:return "To pytanie dotyczy bieżącej sytuacji. Nie potwierdziłem aktualnych informacji.\n"+answer,anchor
 dates=source_dates065.answer(anchor,0)
 # Insert before trailing source list, preserving existing UI source links.
 marker="\nŹródła odczytane przez Boba:"
 parts=answer.split(marker,1)
 out=headline+"\n"+parts[0]+"\n"+dates+"\nNie potwierdzam, że znalezione informacje są najnowsze ani że stan nadal obowiązuje."
 if len(parts)==2:out+=marker+parts[1]
 return out,anchor
