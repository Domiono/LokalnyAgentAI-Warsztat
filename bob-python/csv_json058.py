"""Explicit offline CSV -> new JSON records file; no inferred data types."""
import re,json,os
from csv_check053 import parse
from program_adapters import safe_path
LIMIT=80000;OUT=512*1024
def request(text):
 m=re.fullmatch(r'(?iu)(?:zamień|zamien|przekształć|przeksztalc|przekonwertuj|konwertuj)\s+(?:CSV\s+)?([A-Za-z0-9_./-]{1,160}\.csv)\s+(?:do|na)\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.json)[?!]?',text.strip())
 return m.groups() if m else None
def convert(raw):
 if not raw or len(raw)>LIMIT:raise ValueError('limit')
 text=raw.decode('utf-8-sig','strict')
 if '\0' in text:raise ValueError('nul')
 options=[]
 for sep in (',',';','\t'):
  try:rows=parse(text,sep)
  except ValueError:continue
  if len(rows)>1 and len(rows[0])>1 and all(len(r)==len(rows[0]) for r in rows):options.append(rows)
 if len(options)!=1:raise ValueError('separator/shape')
 rows=options[0];header=rows[0];seen=set()
 for h in header:
  key=h.strip().lower()
  if not key or key in seen or key in ('__proto__','prototype','constructor') or len(h)>160 or any(ord(c)<32 or ord(c)==127 for c in h):raise ValueError('header')
  seen.add(key)
 out=bytearray(b'[\n')
 for row in rows[1:]:
  b=json.dumps(dict(zip(header,row)),ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
  if len(out)+len(b)+4>OUT:raise ValueError('output cap')
  if len(out)>2:out.extend(b',\n')
  out.extend(b)
 out.extend(b'\n]\n')
 return bytes(out),len(rows)-1,len(header)
def run(w,req):
 source=safe_path(w.root,req[0],{'.csv'});dest=safe_path(w.root,req[1],{'.json'},must_exist=False)
 for i,p in enumerate(dest.parent.iterdir()):
  if i>=2000:raise ValueError('too many files')
  if p.name.casefold()==dest.name.casefold():raise FileExistsError('copy exists')
 with source.open('rb') as f:raw=f.read(LIMIT+1)
 out,rows,cols=convert(raw)
 with dest.open('xb') as f:f.write(out);f.flush();os.fsync(f.fileno())
 if dest.read_bytes()!=out:raise OSError('verification')
 return f"Zapisano osobny JSON {req[1]}: {rows} rekordy danych, {cols} kolumn. Wszystkie wartości jako tekst (bez zgadywania typów), formuły są tekstem. Znaki końca wiersza w polach ujednolicono do LF. Oryginał bez zmian; niczego nie wysłano."
