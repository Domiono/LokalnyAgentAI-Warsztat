"""Generate a small, offline, user-defined data-entry form with local CSV export."""
import json,re,os
from natural_chat import fold
from program_adapters import safe_path
BAD="Nie utworzyłem formularza. Podaj od 1 do 8 nazw pól z typem tekst, liczba lub data, oraz nową nazwę HTML."
PAT=re.compile(r"(?iu)(?:zrób|zrob|utwórz|utworz|stwórz|stworz)\s+(?:mi\s+)?formularz(?:\s+(?:w\s+)?HTML)?\s*:\s*(.{3,220}?)\s*[.;]\s*zapisz\s+(?:go\s+)?jako\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.html)[?!]?")
def request(t):
 m=PAT.fullmatch(t.strip())
 return m.groups() if m else None
def parse(body):
 rows=body.split(",");fields=[];seen=set()
 if not 1<=len(rows)<=8:raise ValueError(BAD)
 for row in rows:
  m=re.fullmatch(r"(?iu)([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 _-]{0,35}?)\s*(?:\((tekst|liczba|data)\)|\s+(tekst|liczba|data))",row.strip())
  if not m:raise ValueError(BAD)
  name=" ".join(m[1].split());key=fold(name)
  if key in seen or re.search(r"(?i)secret|token|password|haslo|pesel|credential|private.key",key):raise ValueError(BAD)
  seen.add(key);fields.append({"label":name,"type":(m[2] or m[3]).lower()})
 return fields
HEAD='''<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><title>Formularz</title><style>body{font:17px system-ui,sans-serif;max-width:45rem;margin:1.5rem auto;padding:0 1rem;background:#17212a;color:white}label{display:block;margin:.75rem 0}input,button{box-sizing:border-box;font:inherit;padding:.6rem;border:1px solid #888;border-radius:.5rem}input{width:100%;margin-top:.25rem}button{background:#aee4d7;color:#17212a;margin:.25rem;font-weight:600}output{display:block;margin:.6rem 0}table{border-collapse:collapse;min-width:100%}td,th{border:1px solid #687880;padding:.5rem;text-align:left;overflow-wrap:anywhere}p{color:#cbd5da}#tablewrap{overflow:auto}</style></head>
<body><h1>Formularz</h1><p>Dane pozostają w otwartej stronie. Pobierz CSV przed jej zamknięciem.</p><div id="fields"></div><button id="add" type="button">Dodaj wpis</button><button id="export" type="button">Pobierz CSV</button><output id="status" aria-live="polite"></output><div id="tablewrap"><table><thead><tr id="head"></tr></thead><tbody id="rows"></tbody></table></div><script>
"use strict";
'''
TAIL='''
const fields=document.getElementById("fields"),head=document.getElementById("head"),rows=document.getElementById("rows"),status=document.getElementById("status"),data=[];
function cell(tag,text,parent){const e=document.createElement(tag);e.textContent=text;parent.appendChild(e);return e}
const inputs=spec.map((field,i)=>{const label=cell("label",field.label,fields),box=document.createElement("input");box.id="field"+i;box.maxLength=200;box.autocomplete="off";if(field.type==="data")box.type="date";if(field.type==="liczba")box.inputMode="decimal";label.appendChild(box);cell("th",field.label,head);return box;});
function add(){try{if(data.length>=1000)throw Error("Limit 1000 wpisów; pobierz CSV.");const values=inputs.map((box,i)=>{let v=box.value.trim();if(!v||v.length>200)throw Error("Uzupełnij wszystkie pola.");if(spec[i].type==="liczba"){v=v.replace(",",".");if(!/^-?[0-9]{1,12}(?:\\.[0-9]{1,6})?$/.test(v)||!Number.isFinite(Number(v)))throw Error("Wpisz poprawną liczbę.");}if(spec[i].type==="data"&&(!/^\\d{4}-\\d{2}-\\d{2}$/.test(v)||!Number.isFinite(Date.parse(v))||new Date(v).toISOString().slice(0,10)!==v))throw Error("Wybierz datę.");return v;});
data.push(values);const tr=document.createElement("tr");for(const v of values)cell("td",v,tr);rows.appendChild(tr);for(const box of inputs)box.value="";status.textContent="Liczba wpisów: "+data.length;}catch(e){status.textContent=e.message;}}
function csvCell(value,numeric){let v=String(value);if(!numeric&&/^[=+@\\-\\t\\r\\n]/.test(v))v="'"+v;return '"'+v.replace(/"/g,'""')+'"';}
function csv(){return [spec.map(f=>f.label),...data].map((line,i)=>line.map((v,j)=>csvCell(v,i>0&&spec[j].type==="liczba")).join(";")).join("\\r\\n")+"\\r\\n";}
function download(){if(!data.length){status.textContent="Najpierw dodaj wpis.";return;}const blob=new Blob(["\\ufeff",csv()],{type:"text/csv;charset=utf-8"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="formularz.csv";document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);status.textContent="CSV przygotowany: "+data.length+" wpisów.";}
document.getElementById("add").addEventListener("click",add);
document.getElementById("export").addEventListener("click",download);
</script></body></html>
'''
def build(body):
 fields=parse(body)
 return (HEAD+"const spec="+json.dumps(fields,ensure_ascii=True,separators=(",",":"))+";"+TAIL).encode("utf-8"),fields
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
  body,name=cmd;raw,fields=build(body);save(chat.s.w.root,name,raw)
  from local_app_preview064 import anchor
  return chat.result("Utworzyłem lokalny formularz HTML "+name+". Pola: "+", ".join(f["label"] for f in fields)+". Otwórz plik w przeglądarce, dodawaj wpisy i pobierz CSV przed zamknięciem strony. Bez internetu; dane nie są automatycznie zapisywane. Zapis pliku sprawdzony bajtowo.",anchor=anchor(chat,"form",name,body,raw))
 except FileExistsError:return chat.result("Nie nadpisałem istniejącego pliku. Wskaż nową nazwę HTML.")
 except RuntimeError as e:return chat.result(str(e))
 except (ValueError,OSError,TypeError):return chat.result(BAD)
