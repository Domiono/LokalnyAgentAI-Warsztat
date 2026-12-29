"""Conservative source-only guard for small, single-function typed GDScript.
Not a Godot parser. Return a specific error only for demonstrably invalid shapes.
Never execute candidate code.
"""
import re
GUIDANCE="GDScript 4: nowe zmienne lokalne deklaruj var. Operator % działa na liczbach całkowitych; dla zmiennoprzecinkowego zawijania użyj fposmod lub wrapf. Użyj clampf dla float. Zachowaj typy i nazwy."
def contains_float(expr,names):
    return any(re.search(r"\b"+re.escape(n)+r"\b",expr) for n in names)
def arithmetic(expr):
    return bool(re.fullmatch(r"[A-Za-z0-9_+*/.() \t-]+",expr)) and not re.search(r"\b[A-Za-z_]\w*\s*\(",expr)
def float_mod(expr,names):
    if re.search(r"\b(?:int|floori|ceili|roundi)\s*\(",expr):return False
    for n in names:
        if re.search(r"\b"+re.escape(n)+r"\b\s*%|%\s*\b"+re.escape(n)+r"\b",expr):return True
    for m in re.finditer(r"\(([^()]*)\)\s*%|%\s*\(([^()]*)\)",expr):
        piece=m[1] or m[2]
        if arithmetic(piece) and contains_float(piece,names):return True
    return False
def issue(source):
    if len(source)>8000:return None
    rows=[r for r in source.splitlines() if r.strip() and not r.strip().startswith("#")]
    if len(rows)<3 or len(rows)>20 or rows[0].strip()!="extends RefCounted":return None
    f=re.fullmatch(r"func\s+[A-Za-z_]\w*\(([^()]*)\)\s*->\s*(?:float|int|bool)\s*:",rows[1])
    if not f:return None
    params={}
    for part in f[1].split(","):
        m=re.fullmatch(r"\s*([A-Za-z_]\w*)\s*:\s*(float|int|bool)\s*",part)
        if not m:return None
        params[m[1]]=m[2]
    floats={n for n,t in params.items() if t=="float"};declared=set(params)
    for row in rows[2:]:
        if not row.startswith((" ","\t")) or any(x in row for x in ('"', "'", "#")):return None
        line=row.strip().removesuffix(";")
        if re.match(r"^(?:if |else:|elif |for |while |match |return$)",line):return None
        m=re.fullmatch(r"var\s+([A-Za-z_]\w*)\s*(?::\s*(float|int|bool))?\s*(?::=|=)\s*(.+)",line)
        a=re.fullmatch(r"([A-Za-z_]\w*)\s*=\s*(.+)",line)
        if m:
            declared.add(m[1])
            expr=m[3]
            if m[2]=="float" or (m[2] is None and arithmetic(expr) and contains_float(expr,floats)):floats.add(m[1])
        elif a:
            if a[1] not in declared:return "Nowa zmienna lokalna "+a[1]+" wymaga deklaracji var."
            expr=a[2]
        elif line.startswith("return "):expr=line[7:]
        else:return None
        if float_mod(expr,floats):
            return "Operator % ma operand float. Do zawijania zmiennoprzecinkowego użyj fposmod lub wrapf."
    return None
