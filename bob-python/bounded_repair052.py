"""Two exact named-file numerical bug fixes without running project code."""
import re,ast
from agent import digest
from natural_chat import fold
from offline_checks import only_function,name
PATH=r"([A-Za-z0-9_./-]{1,160}\.(?:gd|py))"
def request(text):
 m=re.fullmatch(r"(?iu)ogranicz\s+(?:przezroczystość|przezroczystosc|alfę|alfe|alpha)\s+w\s+pliku\s+"+PATH+r"\s+do\s+(?:zakresu\s+)?0\s*(?:–|-|do)\s*1[?!]?",text.strip())
 if m:return "alpha",m[1]
 m=re.fullmatch(r"(?iu)popraw\s+(?:stan magazynu|ilość|ilosc)\s+w\s+pliku\s+"+PATH+r"\s+(?:żeby|zeby|aby)\s+nie\s+spada[łl]\s+poniżej\s+(?:zera|0)[?!]?",text.strip())
 if not m:m=re.fullmatch(r"(?iu)popraw\s+(?:stan magazynu|ilosc)\s+w\s+pliku\s+"+PATH+r"\s+(?:zeby|aby)\s+nie\s+spadal\s+ponizej\s+(?:zera|0)[?!]?",text.strip())
 if m:return "stock",m[1]
 m=re.fullmatch(r"(?iu)popraw\s+rabat\s+w\s+pliku\s+"+PATH+r"\s+(?:żeby|zeby|aby)\s+20\s+(?:oznaczało|oznaczalo|znaczyło|znaczylo)\s+20\s*(?:%|procent)[?!]?",text.strip())
 if m:return "percent",m[1]
 m=re.fullmatch(r"(?iu)popraw\s+(?:średnią|srednia)\s+z\s+dwóch\s+liczb\s+w\s+pliku\s+"+PATH+r"[?!]?",text.strip()) or re.fullmatch(r"(?iu)popraw\s+(?:średnią|srednia)\s+z\s+dwoch\s+liczb\s+w\s+pliku\s+"+PATH+r"[?!]?",text.strip())
 return ("mean",m[1]) if m else None

def candidate(kind,source,gd):
 if gd:
  lines=source.splitlines();active=[(i,x.strip()) for i,x in enumerate(lines) if x.strip() and not x.strip().startswith("#")]
  if len(lines)>100 or len(active)!=3 or active[0][1]!="extends RefCounted":return None
  typ="float" if kind in ("alpha","percent","mean") else "int";pattern=r"func ([A-Za-z_]\w*)\(\s*([A-Za-z_]\w*)\s*:\s*"+typ
  if kind in ("stock","percent","mean"):pattern+=r"\s*,\s*([A-Za-z_]\w*)\s*:\s*"+typ
  f=re.fullmatch(pattern+r"\s*\)\s*->\s*"+typ+r"\s*:",active[1][1])
  if not f:return None
  ids=list(f.groups());fn,*args=ids;i,body=active[2]
  if not lines[i].startswith((" ","\t")) or len(set(ids))!=len(ids) or any(x in ("clampf","maxi","null","true","false","func","return","var","self","int","float") for x in ids):return None
  if kind=="alpha" and re.fullmatch(r"(?:[A-Za-z_]*)(?:alpha|opacity|transpar|przezrocz)[A-Za-z_]*",fn,re.I) and re.sub(r"\s+","",body)=="return"+args[0]:return i,f"return clampf({args[0]}, 0.0, 1.0)"
  if kind=="percent" and re.search(r"discount|rabat|price_after",fn,re.I) and re.sub(r"\s+","",body)=="return"+args[0]+"*(1-"+args[1]+")":return i,f"return {args[0]} * (1.0 - {args[1]} / 100.0)"
  if kind=="mean" and re.search(r"average|mean|srednia",fn,re.I) and re.sub(r"\s+","",body) in ("return"+args[0]+"+"+args[1]+"/2","return"+args[0]+"+"+args[1]+"/2.0"):return i,f"return ({args[0]} + {args[1]}) / 2.0"
  if kind=="stock" and re.search(r"stock|inventory|quantity|magazyn|remaining",fn,re.I) and re.sub(r"\s+","",body)=="return"+args[0]+"-"+args[1]:return i,f"return maxi(0, {args[0]} - {args[1]})"
  return None
 result=only_function(source)
 if not result:return None
 f,r=result;args=[x.arg for x in f.args.args];ids=[f.name]+args
 if len(set(ids))!=len(ids) or any(x in ("min","max","bool","float","int") for x in ids):return None
 for arg in f.args.args:
  if arg.annotation is not None and not (isinstance(arg.annotation,ast.Name) and arg.annotation.id in (("float","int") if kind in ("alpha","percent","mean") else ("int",))):return None
 if kind=="alpha" and len(args)==1 and re.search(r"alpha|opacity|transpar|przezrocz",f.name,re.I) and name(r.value,args[0]):return r.lineno-1,f"return max(0.0, min(1.0, {args[0]}))"
 if kind=="percent" and (f.returns is None or isinstance(f.returns,ast.Name) and f.returns.id=="float") and len(args)==2 and re.search(r"discount|rabat|price_after",f.name,re.I) and isinstance(r.value,ast.BinOp) and isinstance(r.value.op,ast.Mult) and name(r.value.left,args[0]):
  right=r.value.right
  if isinstance(right,ast.BinOp) and isinstance(right.op,ast.Sub) and isinstance(right.left,ast.Constant) and type(right.left.value) is int and right.left.value==1 and name(right.right,args[1]):return r.lineno-1,f"return {args[0]} * (1.0 - {args[1]} / 100.0)"
 if kind=="mean" and (f.returns is None or isinstance(f.returns,ast.Name) and f.returns.id=="float") and len(args)==2 and re.search(r"average|mean|srednia",f.name,re.I) and isinstance(r.value,ast.BinOp) and isinstance(r.value.op,ast.Add) and name(r.value.left,args[0]):
  right=r.value.right
  if isinstance(right,ast.BinOp) and isinstance(right.op,ast.Div) and name(right.left,args[1]) and isinstance(right.right,ast.Constant) and type(right.right.value) in (int,float) and right.right.value==2:return r.lineno-1,f"return ({args[0]} + {args[1]}) / 2.0"
 if kind=="stock" and len(args)==2 and re.search(r"stock|inventory|quantity|magazyn|remaining",f.name,re.I) and isinstance(r.value,ast.BinOp) and isinstance(r.value.op,ast.Sub) and name(r.value.left,args[0]) and name(r.value.right,args[1]):return r.lineno-1,f"return max(0, {args[0]} - {args[1]})"
 return None
def prepare(w,req):
 kind,path=req;source=w.read(path);c=candidate(kind,source,path.lower().endswith(".gd"))
 if c is None:raise ValueError("Nie znalazłem dokładnego obsługiwanego wzorca w tym pliku.")
 i,new=c;rows=source.splitlines(keepends=True);old=rows[i];indent=old[:len(old)-len(old.lstrip(" \t"))];end="\r\n" if old.endswith("\r\n") else "\n" if old.endswith("\n") else ""
 rows[i]=indent+new+end;next="".join(rows)
 if next==source:raise ValueError("Brak zmiany.")
 if kind=="alpha":
  ok=all(max(0.0,min(1.0,v))==r for v,r in [(-2,0),(.25,.25),(1,1),(3,1)])
  desc="Próbki −2→0, 0,25→0,25, 1→1, 3→1."
 elif kind=="percent":
  ok=all(abs(price*(1.0-percent/100.0)-expected)<1e-8 for price,percent,expected in [(100,20,80),(200,10,180),(10,0,10),(10,100,0),(50,12.5,43.75)])
  desc="Próbki 100 przy 20%→80, 200 przy 10%→180, 0% bez zmiany. Zmienia konwencję wejścia z ułamka na procent."
 elif kind=="mean":
  ok=all(abs((a+b)/2.0-r)<1e-8 for a,b,r in [(8,2,5),(10,0,5),(-8,2,-3),(1.5,2.5,2),(0,0,0)])
  desc="Próbki 8 i 2→5, 10 i 0→5, −8 i 2→−3. Poprawia kolejność działań (suma przed dzieleniem)."
 else:
  ok=all(max(0,a-b)==r for a,b,r in [(8,2,6),(2,8,0),(0,1,0),(8,0,8)])
  desc="Próbki 8−2→6, 2−8→0, 0−1→0, 8−0→8."
 if not ok:raise ValueError("Weryfikacja arytmetyczna niezaliczona.")
 proposal=w.propose(path,next,expected=digest(source))
 return proposal,desc
