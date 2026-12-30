"""Read explicit Animation subresources in a bounded Godot text file."""
import re
from decimal import Decimal
from program_adapters import safe_path
from project_read import scrub
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+animacje\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.(?:tscn|tres))[?!]?",text.strip())
 return m.group(1) if m else None
def report(source):
 if len(source)>80000 or ('-----BEGIN ' in source and 'PRIVATE KEY-----' in source):raise ValueError("limit")
 lines=source.lstrip('\ufeff').splitlines()
 if not lines or not re.fullmatch(r"\[gd_(?:scene|resource)\b[^\r\n]*\]",lines[0]) or len(lines)>5000:raise ValueError("header")
 root=bool(re.match(r'^\[gd_resource\s+type="Animation"(?:\s|\])',lines[0]))
 # Hold multiline string syntax; candidate sections must be exact text headers.
 if '"""' in source or "'''" in source:raise ValueError("literal")
 for line in lines:
  quoted=False;escaped=False
  for c in line:
   if escaped:escaped=False;continue
   if quoted and c=='\\':escaped=True;continue
   if not quoted and c==';':break
   if c=='"':quoted=not quoted
  if quoted:raise ValueError("multiline literal")
 rows=[];current=None
 for n,line in enumerate(lines[1:],2):
  if re.match(r'^\[[A-Za-z_]',line):
   current=None
   m=re.fullmatch(r'\[sub_resource type="Animation" id="([A-Za-z0-9_.-]{1,80})"\]',line)
   if m or (root and line=='[resource]'):
    current={'id':m[1] if m else 'resource','line':n,'length':None,'loop':None};rows.append(current)
  elif current is not None:
   m=re.fullmatch(r'length\s*=\s*([0-9]{1,6}(?:\.[0-9]{1,6})?)',line)
   if m:
    if current['length'] is not None:raise ValueError("duplicate")
    current['length']=format(Decimal(m[1]).normalize(),'f')
   elif re.match(r'^length\s*=',line):raise ValueError("length")
   m=re.fullmatch(r'loop_mode\s*=\s*([012])',line)
   if m:
    if current['loop'] is not None:raise ValueError("duplicate")
    current['loop']=('bez pętli','pętla','ping-pong')[int(m[1])]
   elif re.match(r'^loop_mode\s*=',line):raise ValueError("loop")
 answer=f"Jawne lokalne zasoby Animation: {len(rows)}."
 for r in rows[:12]:
  name=r['id']
  if scrub(name)!=name or re.search(r'(?i)secret|token|password|credential|private_key',name):name='[ukryta nazwa]'
  length=r['length']+' s' if r['length'] is not None else 'brak deklaracji'
  answer+=f"\n• {name} (wiersz {r['line']}): długość {length}; tryb {r['loop'] or 'brak deklaracji'}."
 if len(rows)>12:answer+="\nLista skrócona do 12."
 return answer+"\nTylko jawne wartości w tym pliku; zasobów zewnętrznych, importu, domyślnych wartości ani odtwarzania nie sprawdzałem. Plik bez zmian."
def run(w,path):
 p=safe_path(w.root,path,{'.tscn','.tres'})
 with p.open('rb') as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError("limit")
 return report(raw.decode('utf-8-sig'))
