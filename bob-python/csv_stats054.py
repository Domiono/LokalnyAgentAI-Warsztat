"""Model-free bounded numerical CSV summary with strict decimal policy."""
import re
from decimal import Decimal,localcontext,ROUND_HALF_EVEN
from csv_check053 import parse
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:podsumuj|policz|oblicz statystyki)\s+kolumn(?:ę|e|y)\s+([A-Za-z0-9_ąćęłńóśźż .-]{1,80})\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.csv)[?!]?",text.strip())
 return (m[2],m[1].strip()) if m else None
NUM=re.compile(r"[+-]?[0-9]{1,12}(?:[.,][0-9]{1,8})?")
def display(d):
 if not d:return "0"
 return format(d.normalize(),"f").replace(".",",")
def report(text,column):
 candidates=[]
 for sep in (",",";","\t"):
  try:rows=parse(text,sep)
  except ValueError:continue
  if rows and len(rows[0])>1:candidates.append(rows)
 if len(candidates)!=1:return "Nie potwierdziłem jednoznacznego separatora CSV. Nie obliczam statystyk."
 rows=candidates[0];header=rows[0];indexes=[i for i,x in enumerate(header) if x.strip().casefold()==column.casefold()]
 if len(indexes)!=1:return "Nie potwierdziłem jednej kolumny o wskazanym nagłówku."
 idx=indexes[0];values=[];empty=invalid=shape=0
 for row in rows[1:]:
  if len(row)!=len(header):shape+=1;continue
  cell=row[idx].strip()
  if not cell:empty+=1
  elif not NUM.fullmatch(cell):invalid+=1
  else:values.append(Decimal(cell.replace(",",".")))
 answer=f"Kolumna {column}: liczby {len(values)}, puste {empty}, nieliczbowe {invalid}, niezgodna liczba kolumn {shape}."
 if values:
  with localcontext() as ctx:
   ctx.prec=40;total=sum(values,Decimal(0));mean=(total/Decimal(len(values))).quantize(Decimal("0.000001"),rounding=ROUND_HALF_EVEN)
   answer+=f"\nSuma: {display(total)}; minimum: {display(min(values))}; maksimum: {display(max(values))}; średnia (do 6 miejsc): {display(mean)}."
 else:answer+="\nBrak liczb do obliczenia."
 if empty or invalid or shape:answer+="\nWynik częściowy, tylko z poprawnych liczbowych rekordów."
 return answer+"\nPrzecinek lub kropka to separator dziesiętny; nie rozpoznaję separatorów tysięcy. Nie wykonuję formuł ani nie zmieniam pliku."
def run(w,path,column):
 p=safe_path(w.root,path,{".csv"})
 with p.open("rb") as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError("CSV za duży.")
 return report(raw.decode("utf-8","strict"),column)
