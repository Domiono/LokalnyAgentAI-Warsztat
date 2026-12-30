"""Show actual locally saved verified lessons, distinct from model training."""
import re
import unicodedata
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
def request(text):
 t=fold(text.strip()).rstrip(" ?!.")
 if t in ("czego sie nauczyles","czego sie juz nauczyles","czego sie nauczyles podczas pracy","pokaz doswiadczenia","pokaz sprawdzone doswiadczenia"):return ""
 m=re.fullmatch(r"(?:pokaz|przypomnij) (?:sprawdzone )?doswiadczenia (?:o|dotyczace|zwiazane z) (.{2,80})",t)
 return m[1].strip() if m else None
_EMAIL = re.compile(r"(?i)[\w.+-]+@[\w.-]+\.[a-z]{2,}")
_SECRET = re.compile(r"""(?i)(?:secret|credential|private_key|api[_-]?key)\s*["']?\s*[:=]""")


def _private(text):
    return (sensitive(text) or scrub(text) != text or _SECRET.search(text)
            or "@" in text and _EMAIL.search(text))


def safe(text):
    if not isinstance(text, str) or not text.strip():
        return "[ukryty wpis]"
    # Check the whole entry before shortening it. Do not let zero-width
    # characters split a sensitive label, identifier or address.
    controls = {ord(c): None for c in set(text) if unicodedata.category(c) in ("Cc", "Cf")}
    joined = text.translate(controls)
    visible = " ".join(text.translate(dict.fromkeys(controls, " ")).split())
    if not visible or _private(visible) or joined != visible and _private(joined):
        return "[ukryty wpis]"
    return visible[:180].encode("utf-16-le", errors="replace")[:360].decode("utf-16-le", errors="ignore")


def report(rows,q):
 verified=[];manual=0
 terms=set(re.findall(r"[a-z0-9]{2,}",fold(q)))
 for task,lesson,evidence in rows[:50]:
  if not isinstance(evidence,dict) or evidence.get("result")!="success":manual+=1;continue
  t,l=safe(task),safe(lesson)
  if "[ukryty wpis]" in (t,l):continue
  words=set(re.findall(r"[a-z0-9]{2,}",fold(t+" "+l)))
  verified.append((t,l,bool(not terms or terms.issubset(words))))
 lines=[f"Zapisane sprawdzone doświadczenia (ostatnie maks. 50): {len(verified)}. Wnioski bez potwierdzonego wyniku: {manual}."]
 matched=[(t,l) for t,l,match in verified if match]
 if q:lines.append(f"Dopasowane doświadczenia: {len(matched)}.")
 for t,l in matched[:5]:lines.append("• "+t+": "+l)
 if not matched:lines.append("Nie mam pasujących potwierdzonych doświadczeń.")
 lines.append("To lokalna pamięć wyników, nie trening wag modelu. Nie pobierałem ani nie wysyłałem danych.")
 return "\n".join(lines)
def run(memory,q):
 from advice059 import report_rows
 return report(report_rows(memory.db),q)
