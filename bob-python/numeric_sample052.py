"""Explicit example checking in a named pure arithmetic function. No execution."""
import re,math,ast
from pathlib import Path
from safe_math_check import pure_functions,gd_pure_functions
NUMBER=r"-?\d+(?:[.,]\d+)?"
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|przetestuj)\s+funkcj(?:ę|e)\s+([A-Za-z_]\w*)\s+w\s+pliku\s+([^\r\n]+?\.(?:py|gd))\s+dla\s+("+NUMBER+r"(?:\s*;\s*"+NUMBER+r"){0,3})\s+(?:oczekuję|oczekuje|oczekiwany wynik)\s+("+NUMBER+r")[.!?]?",text.strip())
 if not m:return None
 fn,path,args,expected=m.groups()
 vals=[float(v.strip().replace(",",".")) for v in args.split(";")];want=float(expected.replace(",","."))
 if not all(math.isfinite(x) and abs(x)<=1e9 for x in vals+[want]):return None
 return fn,path.strip(),vals,want
def allowed(line):
 # Matching both platforms: no calls, comparison, modulo/floor division or nonfinite values.
 return re.fullmatch(r"\s*return\s+[A-Za-z_0-9.()+*/\- \t]{1,300}\s*",line) and "//" not in line and "**" not in line
def evaluate(source,req):
 fn,path,args,expected=req
 rows=source.splitlines();ext=Path(path).suffix.lower()
 if ext==".py":
  # Require a simple unique arithmetic function and reject unsupported operators.
  matches=[(n,v,l) for n,v,l in pure_functions(source,args) if n==fn and allowed(rows[l-1])]
 else:
  matches=[(n,v,l) for n,v,l,_ in gd_pure_functions(source,args) if n==fn and allowed(rows[l-1])]
  matches=[(n,v,l) for n,v,l in matches if not any(t.isdigit() for t in re.findall(r"[A-Za-z_]\w*|\d+(?:\.\d+)?",rows[l-1]))]
  # GDScript integer division differs; only declared float parameters and float return.
  matches=[(n,v,l) for n,v,l in matches if any(re.fullmatch(r"func\s+"+re.escape(fn)+r"\(\s*[A-Za-z_]\w*\s*:\s*float(?:\s*,\s*[A-Za-z_]\w*\s*:\s*float)*\s*\)\s*->\s*float\s*:\s*",x) for x in rows[:l-1])]
 return matches[0][1] if len(matches)==1 else None
def run(w,req):
 fn,path,args,expected=req;value=evaluate(w.read(path),req)
 intro=f"{path}: {fn} dla {args}. "
 if value is None:return intro+"Nie mogę bezpiecznie obliczyć tej funkcji: obsługuję wyłącznie prosty, jednoznaczny return z arytmetyką."
 ok=math.isclose(value,expected,rel_tol=1e-9,abs_tol=1e-9)
 return intro+f"Obliczony wynik {value:.9g}, oczekiwany {expected:.9g}. "+("Przykład zgodny." if ok else "Przykład niezgodny.")+" Nie uruchomiłem kodu projektu ani nie zapisałem zmian."
