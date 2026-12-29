"""Recognize one pure GDScript speed update pattern and validate only its coast branch.
Never execute project code, and do not infer unspecified vehicle semantics elsewhere.
"""
import re,unicodedata,math
def detect(task,source):
    t=''.join(c for c in unicodedata.normalize("NFKD",task.lower().replace("ł","l")) if not unicodedata.combining(c))
    if not re.search(r"\bpo (?:puszczeniu|zwolnieniu) (?:gazu|przycisku gazu)\b.{0,100}\b(?:dalej|nadal)\b",t):return None
    lines=source.splitlines();matches=[]
    for i in range(len(lines)-5):
        d=re.fullmatch(r"func\s+\w+\(\s*(speed|velocity)\s*:\s*float\s*,\s*(throttle|accelerator)\s*:\s*float\s*,\s*(delta|dt)\s*:\s*float\s*\)\s*->\s*float\s*:",lines[i])
        if not d:continue
        v,th,dt=d.groups()
        if not re.fullmatch(r"([ \t]+)if\s+"+th+r"\s*!=\s*0(?:\.0)?\s*:",lines[i+1]):continue
        if not re.fullmatch(r"[ \t]+"+v+r"\s*=\s*clampf\(\s*"+v+r"\s*\+\s*"+th+r"\s*\*\s*(?:\d+(?:\.\d+)?)\s*\*\s*"+dt+r"\s*,\s*-\d+(?:\.\d+)?\s*,\s*\d+(?:\.\d+)?\s*\)",lines[i+2]):continue
        if not re.fullmatch(r"[ \t]+else\s*:",lines[i+3]) or not re.fullmatch(r"[ \t]+"+v+r"\s*=\s*"+v+r"\s*(?:#.*)?",lines[i+4]) or not re.fullmatch(r"[ \t]+return\s+"+v+r"\s*",lines[i+5]):continue
        matches.append((i+4,v,dt))
    return matches[0] if len(matches)==1 else None
def guidance(case):
    _,v,dt=case
    return f"Zmien tylko wiersz pozostawiajacy predkosc bez zmian. Po zwolnieniu gazu predkosc ma zblizac sie do zera od obu stron, a nie tylko byc ograniczona do przedzialu. Uzyj {v} = move_toward({v}, 0.0, dodatnia_stala * {dt}) z dodatnia liczbowa stala (np. 5.0). Zachowaj przyspieszenie i cofanie. Nie zmieniaj innych wierszy."
def verify(before,after,case):
    i,v,dt=case;a=before.splitlines();b=after.splitlines()
    if len(a)!=len(b) or a[:i]!=b[:i] or a[i+1:]!=b[i+1:]:return False
    m=re.fullmatch(r"[ \t]+"+v+r"\s*=\s*move_toward\(\s*"+v+r"\s*,\s*0(?:\.0)?\s*,\s*(\d+(?:\.\d+)?)\s*\*\s*"+dt+r"\s*\)\s*(?:#.*)?",b[i])
    if not m:return False
    rate=float(m[1])
    if not math.isfinite(rate) or not 0<rate<=20:return False
    # Declared pure move_toward expression; samples from both travel directions.
    step=lambda speed,t:math.copysign(max(0,abs(speed)-rate*t),speed)
    return all(abs(step(v,.1))<abs(v) and step(v,.1)*v>=0 for v in (10.,-10.)) and step(0,1)==0
