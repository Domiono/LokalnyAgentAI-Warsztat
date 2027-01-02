"""Generate a small offline HTML calculator from a safe bounded arithmetic description."""
import json,re,os
from natural_chat import fold
from program_adapters import safe_path
BAD="Nie utworzyłem kalkulatora. Podaj wzór z prostymi nazwami pól, liczbami, nawiasami i działaniami plus, minus, razy lub przez, oraz nową nazwę HTML."
PAT=re.compile(r"(?iu)(?:zrób|zrob|utwórz|utworz|stwórz|stworz)\s+(?:mi\s+)?kalkulator(?:\s+(?:w\s+)?HTML)?\s*:\s*(.{3,220}?)\s*[.;,]\s*zapisz\s+(?:go\s+)?jako\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.html)[?!]?")
def request(t):
 m=PAT.fullmatch(t.strip())
 return m.groups() if m else None
def operators(s):
 # Lexical grammar shared with the exact chat calculator (not a task rule).
 s=re.sub(r"\bpodzielone przez\b"," / ",s)
 for key,val in (("plus","+"),("minus","-"),("razy","*"),("przez","/")):s=re.sub(r"\b"+key+r"\b"," "+val+" ",s)
 return s
def parse(formula):
 s=operators(" ".join(fold(formula).split()))
 tokens=re.findall(r"[a-z][a-z0-9_]{0,23}|[0-9]{1,8}(?:[.,][0-9]{1,6})?|[()+*/-]",s)
 if len(tokens)>31 or "".join(tokens)!=re.sub(r"\s","",s):raise ValueError(BAD)
 out=[];ops=[];names=[];want=True;preced={"+":1,"-":1,"*":2,"/":2}
 for t in tokens:
  if re.fullmatch(r"[a-z][a-z0-9_]{0,23}",t):
   if not want or t in ("eval","script","alert","window","document","function","fetch","haslo","token","password","secret"):raise ValueError(BAD)
   if t not in names:names.append(t)
   out.append(["v",names.index(t)]);want=False
  elif t[0].isdigit():
   if not want or not float(t.replace(",","."))<=1e8:raise ValueError(BAD)
   out.append(["n",float(t.replace(",","."))]);want=False
  elif t=="(":
   if not want or len(ops)>=12:raise ValueError(BAD)
   ops.append(t)
  elif t==")":
   if want or "(" not in ops:raise ValueError(BAD)
   while ops[-1]!="(":out.append(["o",ops.pop()])
   ops.pop()
  elif t in preced:
   if want:raise ValueError(BAD)
   while ops and ops[-1] in preced and preced[ops[-1]]>=preced[t]:out.append(["o",ops.pop()])
   ops.append(t);want=True
  else:raise ValueError(BAD)
 if want or "(" in ops or not 1<=len(names)<=6:raise ValueError(BAD)
 out.extend(["o",t] for t in reversed(ops));n=0
 for k,_ in out:
  n+=1 if k!="o" else -1
  if n<1:raise ValueError(BAD)
 if n!=1 or not any(k=="o" for k,_ in out):raise ValueError(BAD)
 return names,out
HEAD='''<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><title>Kalkulator</title><style>body{font:18px system-ui,sans-serif;max-width:28rem;margin:2rem auto;padding:0 1rem;background:#17212a;color:white}label{display:block;margin:1rem 0}input,button{box-sizing:border-box;width:100%;font:inherit;padding:.7rem;border:1px solid #888;border-radius:.5rem}button{background:#aee4d7;color:#17212a;font-weight:600}output{display:block;margin:1rem 0;white-space:pre-wrap}p{color:#cbd5da}</style></head>
<body><h1>Kalkulator</h1><p id="formula"></p><div id="fields"></div><button id="calculate" type="button">Oblicz</button><output id="result" aria-live="polite"></output><script>
"use strict";
'''
TAIL='''
const fields=document.getElementById("fields"),result=document.getElementById("result");
document.getElementById("formula").textContent=spec.formula;
const inputs=spec.names.map((name,i)=>{const label=document.createElement("label"),box=document.createElement("input");label.textContent=name;box.id="field"+i;box.inputMode="decimal";box.autocomplete="off";label.appendChild(box);fields.appendChild(label);return box;});
function calculate(){try{const values=inputs.map(box=>{const t=box.value.trim().replace(",",".");if(!/^-?(?:[0-9]{1,12})(?:\\.[0-9]{1,8})?$/.test(t))throw Error("Uzupełnij wszystkie pola liczbami.");const v=Number(t);if(!Number.isFinite(v)||Math.abs(v)>1e12)throw Error("Liczba poza zakresem.");return v;});const s=[];
for(const [kind,v] of spec.ops){if(kind==="v")s.push(values[v]);else if(kind==="n")s.push(v);else{const b=s.pop(),a=s.pop();if(v==="/"&&b===0)throw Error("Nie można dzielić przez zero.");const c=v==="+"?a+b:v==="-"?a-b:v==="*"?a*b:a/b;if(!Number.isFinite(c)||Math.abs(c)>1e12)throw Error("Wynik poza zakresem.");s.push(c);}}
result.textContent=String(Number(s[0].toFixed(6)));}catch(e){result.textContent=e.message;}}
document.getElementById("calculate").addEventListener("click",calculate);
</script></body></html>
'''
def build(formula):
 names,out=parse(formula)
 # Preserve only safe normalized tokens. No user code or HTML enters script.
 spec={"formula":" ".join(fold(formula).split()),"names":names,"ops":out}
 data=(HEAD+"const spec="+json.dumps(spec,ensure_ascii=True,separators=(",",":"))+";"+TAIL).encode("utf-8")
 return data,names
def save(root,name,data):
 p=safe_path(root,name,{".html"},must_exist=False)
 for i,q in enumerate(p.parent.iterdir()):
  if i>=3000:raise ValueError(BAD)
  if q.name.casefold()==name.casefold():raise FileExistsError(name)
 try:
  with p.open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
  if p.read_bytes()!=data:raise OSError("verification")
 except FileExistsError:raise
 except OSError as e:raise RuntimeError("Nie potwierdziłem zapisu; sprawdź nowy plik przed ponowieniem.") from e
def handle(chat,cmd):
 try:
  formula,name=cmd;raw,names=build(formula);save(chat.s.w.root,name,raw)
  from local_app_preview064 import anchor
  return chat.result("Utworzyłem działający lokalnie kalkulator HTML "+name+". Pola: "+", ".join(names)+". Otwórz plik w przeglądarce, wpisz liczby i naciśnij Oblicz. Nie używa internetu; wyświetla do sześciu miejsc po przecinku. Zapis sprawdzony bajtowo.",anchor=anchor(chat,"calculator",name,formula,raw))
 except FileExistsError:return chat.result("Nie nadpisałem istniejącego pliku. Wskaż nową nazwę HTML.")
 except RuntimeError as e:return chat.result(str(e))
 except (ValueError,OSError,TypeError):return chat.result(BAD)
