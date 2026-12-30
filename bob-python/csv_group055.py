"""Bounded model-free grouped sums of numeric CSV values."""
import re
from decimal import Decimal
from csv_check053 import parse
from csv_stats054 import NUM,display
from program_adapters import safe_path
from project_read import scrub
HEAD=r"[A-Za-z0-9_ąćęłńóśźż .-]{1,80}"
def request(text):
 m=re.fullmatch(rf"(?iu)(?:podsumuj|zsumuj)\s+kolumn(?:ę|e|y)\s+({HEAD})\s+według\s+kolumny\s+({HEAD})\s+w\s+pliku\s+([A-Za-z0-9_./-]{{1,160}}\.csv)[?!]?",text.strip())
 if not m:m=re.fullmatch(rf"(?iu)(?:podsumuj|zsumuj)\s+kolumn(?:ę|e|y)\s+({HEAD})\s+wedlug\s+kolumny\s+({HEAD})\s+w\s+pliku\s+([A-Za-z0-9_./-]{{1,160}}\.csv)[?!]?",text.strip())
 return (m[3],m[1].strip(),m[2].strip()) if m else None
def report(text,value,group,details=None):
 options=[]
 for sep in (",",";","\t"):
  try:rows=parse(text,sep)
  except ValueError:continue
  if rows and len(rows[0])>1:options.append(rows)
 if len(options)!=1:return "Nie potwierdziłem jednoznacznego separatora CSV. Nie obliczam sum grup."
 rows=options[0];header=rows[0];idx=[i for i,x in enumerate(header) if x.strip().casefold()==value.casefold()];gidx=[i for i,x in enumerate(header) if x.strip().casefold()==group.casefold()]
 if len(idx)!=1 or len(gidx)!=1 or idx==gidx:return "Wymagane dwa różne, jednoznaczne nagłówki kolumn."
 if re.search(r"(?i)pass|haslo|hasło|token|secret|credential|private.key|api.key|pesel|pin|numer.karty",group):return "Nie grupuję danych według chronionego nagłówka."
 groups={};count=empty=invalid=bad_group=shape=0;total=Decimal(0)
 for row in rows[1:]:
  if len(row)!=len(header):shape+=1;continue
  label=row[gidx[0]].strip();cell=row[idx[0]].strip()
  if not label or len(label)>80 or not label.isprintable() or label[0] in "=+-@" or scrub(label)!=label:bad_group+=1;continue
  if not cell:empty+=1;continue
  if not NUM.fullmatch(cell):invalid+=1;continue
  n,v=groups.get(label,(0,Decimal(0)));amount=Decimal(cell.replace(",","."))
  groups[label]=(n+1,v+amount);count+=1;total+=amount
 if details is not None:details.update(groups=groups,count=count,partial=bool(empty or invalid or bad_group or shape),total=total)
 result=f"Sumy kolumny {value} według {group}: {len(groups)} grup, {count} poprawnych rekordów; razem {display(total)}."
 for name,(n,amount) in sorted(groups.items(),key=lambda x:(-x[1][1],x[0]))[:12]:result+=f"\n• {name}: {display(amount)} ({n} rekordów)"
 if len(groups)>12:result+="\nPokazano 12 grup o największych sumach; suma razem obejmuje wszystkie."
 result+=f"\nPominięte: puste wartości {empty}, nieliczbowe {invalid}, brak/nieobsługiwana nazwa grupy {bad_group}, zły układ {shape}."
 if empty or invalid or bad_group or shape:result+=" Wynik częściowy."
 return result+"\nGrupy według dokładnej nazwy po usunięciu skrajnych spacji, liczby dziesiętne, bez wykonywania formuł i zmian pliku."
def run(w,path,value,group):
 p=safe_path(w.root,path,{".csv"})
 with p.open("rb") as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError("CSV za duży.")
 return report(raw.decode("utf-8","strict"),value,group)
