"""Read-only comparison of exact key sets across two CSVs; no join or value disclosure."""
import re
from csv_check053 import parse
from program_adapters import safe_path
from csv_keys057 import HEAD
PATH=r'([A-Za-z0-9_./-]{1,160}\.csv)'
def request(text):
 m=re.fullmatch(rf'(?iu)(?:porównaj|porownaj)\s+klucze\s+kolumny\s+({HEAD})\s+w\s+plikach\s+{PATH}\s+(?:i|oraz)\s+{PATH}[?!]?',text.strip())
 return (m[2],m[3],m[1].strip()) if m else None
def inventory(text,key):
 options=[]
 for sep in (',',';','\t'):
  try:rows=parse(text,sep)
  except ValueError:continue
  if rows and len(rows[0])>1:options.append(rows)
 if len(options)!=1:raise ValueError('separator')
 rows=options[0];header=rows[0];ix=[i for i,h in enumerate(header) if h.strip(" \t\n\r\v\f").lower()==key.lower()]
 if len(ix)!=1:raise ValueError('header')
 keys={};blank=bad=0
 for n,row in enumerate(rows[1:],2):
  if len(row)!=len(header):bad+=1;continue
  cell=row[ix[0]]
  if not cell.strip(" \t\n\r\v\f"):blank+=1;continue
  keys.setdefault(cell,[]).append(n)
 return keys,blank,bad
def report(a,b,key):
 x,xe,xb=inventory(a,key);y,ye,yb=inventory(b,key)
 shared=len(x.keys()&y.keys());left=len(x.keys()-y.keys());right=len(y.keys()-x.keys())
 xd=sum(len(v)>1 for v in x.values());yd=sum(len(v)>1 for v in y.values())
 out=f'Porównanie kluczy CSV: wspólne {shared}, tylko pierwszy {left}, tylko drugi {right}.\nPierwszy: unikalne klucze {len(x)}, powtórzone grupy {xd}, puste {xe}, zły układ {xb}. Drugi: unikalne klucze {len(y)}, powtórzone grupy {yd}, puste {ye}, zły układ {yb}.'
 for label,groups,other in [('tylko pierwszy',x,y),('tylko drugi',y,x)]:
  indices=[n for k,v in groups.items() if k not in other for n in v]
  if indices:out+='\n• '+label+' — numery rekordów: '+', '.join(map(str,sorted(indices)[:12]))+(' i dalsze' if len(indices)>12 else '')+'.'
 if xe or xb or ye or yb:out+='\nWynik częściowy, pominięto puste lub nieprawidłowe rekordy.'
 return out+'\nPorównuję dokładne klucze (wielkość liter i spacje), liczby dotyczą różnych wartości, nie liczby wierszy. Numeruję rekordy z nagłówkiem jako 1. Nie pokazuję pól, nie łączę ani nie zmieniam plików.'
def run(w,a,b,key):
 paths=[safe_path(w.root,p,{'.csv'}) for p in (a,b)]
 if paths[0]==paths[1]:raise ValueError('different files')
 values=[]
 for p in paths:
  with p.open('rb') as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError('limit')
  values.append(raw.decode('utf-8','strict'))
 return report(*values,key)
