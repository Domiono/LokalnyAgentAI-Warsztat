"""Read-only bounded audit of repeated CSV key values, without displaying cells."""
import re
from csv_check053 import parse
from program_adapters import safe_path
HEAD=r'[A-Za-z0-9_ąćęłńóśźż .-]{1,80}'
def request(text):
 m=re.fullmatch(rf'(?iu)(?:sprawdź|sprawdz)\s+(?:powtórzenia|powtorzenia|duplikaty)\s+w\s+kolumnie\s+({HEAD})\s+w\s+pliku\s+([A-Za-z0-9_./-]{{1,160}}\.csv)[?!]?',text.strip())
 return (m[2],m[1].strip()) if m else None
def report(text,key):
 options=[]
 for sep in (',',';','\t'):
  try:rows=parse(text,sep)
  except ValueError:continue
  if rows and len(rows[0])>1:options.append(rows)
 if len(options)!=1:return 'Nie potwierdziłem jednoznacznego separatora CSV. Nie sprawdzam duplikatów.'
 rows=options[0];header=rows[0];ix=[i for i,h in enumerate(header) if h.strip(" \t\n\r\v\f").lower()==key.lower()]
 if len(ix)!=1:return 'Wymagany jeden jednoznaczny nagłówek kolumny.'
 groups={};empty=shape=0
 for n,row in enumerate(rows[1:],2):
  if len(row)!=len(header):shape+=1;continue
  cell=row[ix[0]]
  if not cell.strip(" \t\n\r\v\f"):empty+=1;continue
  groups.setdefault(cell,[]).append(n)
 repeats=[v for v in groups.values() if len(v)>1]
 answer=f'CSV: grupy powtórzeń {len(repeats)}, rekordy w grupach {sum(map(len,repeats))}, nadmiarowe rekordy {sum(len(v)-1 for v in repeats)}. Puste klucze {empty}, zły układ {shape}.'
 for v in repeats[:8]:answer+='\n• Numery rekordów: '+', '.join(map(str,v[:10]))+(' i dalsze' if len(v)>10 else '')+'.'
 if len(repeats)>8:answer+='\nPokazano pierwsze 8 grup.'
 if empty or shape:answer+='\nWynik częściowy, pominięto puste lub nieprawidłowe rekordy.'
 return answer+'\nNumeruję rekordy z nagłówkiem jako 1 (nie linie tekstu). Porównuję dokładne wartości, rozróżniam wielkość liter i spacje. Nie pokazuję pól, nie wykonuję formuł i nie zmieniam pliku.'
def run(w,path,key):
 p=safe_path(w.root,path,{'.csv'})
 with p.open('rb') as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError('limit')
 return report(raw.decode('utf-8','strict'),key)
