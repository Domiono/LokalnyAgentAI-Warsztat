"""Show actual locally saved verified lessons, distinct from model training."""
import re,json
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
def request(text):
 t=fold(text.strip()).rstrip(" ?!.")
 if t in ("czego sie nauczyles","czego sie juz nauczyles","czego sie nauczyles podczas pracy","pokaz doswiadczenia","pokaz sprawdzone doswiadczenia"):return ""
 m=re.fullmatch(r"(?:pokaz|przypomnij) (?:sprawdzone )?doswiadczenia (?:o|dotyczace|zwiazane z) (.{2,80})",t)
 return m[1].strip() if m else None
def safe(text):
 if not isinstance(text,str) or not text.strip():return "[ukryty wpis]"
 if sensitive(text) or scrub(text)!=text or re.search(r"(?i)(?:[\w.+-]+@[\w.-]+\.[a-z]{2,}|\b\d{11}\b|\b(?:ghp_|github_pat_|tvly-)[\w-]+|-----BEGIN .*PRIVATE KEY-----)",text):return "[ukryty wpis]"
 return " ".join(text.split())[:180]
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
 rows=[]
 for t,l,e in memory.db.execute("SELECT task,lesson,evidence FROM lessons ORDER BY id DESC LIMIT 50").fetchall():
  try:e=json.loads(e) if e else None
  except (ValueError,TypeError):e=None
  rows.append((t,l,e))
 return report(rows,q)
