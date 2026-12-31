"""Read bounded public CSV as inert visible table cells.
Reuse the existing strict CSV parser and never infer or execute formulas.
"""
from csv_check053 import parse
def visible(text,tsv=False):
 if not isinstance(text,str) or len(text)>80000:raise ValueError("Publiczny CSV przekracza limit 80 tys. znaków.")
 candidates=[]
 for sep in (("\t",) if tsv else (",",";","\t")):
  try:rows=parse(text,sep)
  except ValueError:continue
  if len(rows)>=2 and len(rows[0])>=2 and all(len(r)==len(rows[0]) for r in rows):candidates.append((sep,rows))
 if len(candidates)!=1:raise ValueError("Nie potwierdziłem jednoznacznego, prostokątnego publicznego CSV.")
 sep,rows=candidates[0];width=len(rows[0]);limited=len(rows)>8 or width>6 or any(len(" ".join(v.split()))>80 for r in rows[:8] for v in r[:6])
 sample=[[" ".join(v.split())[:80] for v in r[:6]] for r in rows[:8]]
 names={",":"przecinek",";":"średnik","\t":"tabulator"}
 return {"tables":[sample],"skipped":0,"limited":limited},f"Publiczny CSV: {len(rows)-1} rekordów danych, {width} kolumn; separator {names[sep]}. Pierwszy rekord traktuję jako nagłówek. "+("Zapisana tabela to ograniczona próbka, nie pełny plik. " if limited else "Zapisana tabela obejmuje wszystkie odczytane wiersze i kolumny. ")+"Napisz „Pokaż tabele z tej strony”. Odstępy w komórkach są znormalizowane; formuł nie wykonuję."
