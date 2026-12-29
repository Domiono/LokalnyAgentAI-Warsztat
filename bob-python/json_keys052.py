"""Read-only duplicate-key check. Equal decoded keys in the same object only."""
import json,re
def requested(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|znajdź|znajdz)\s+(?:powtarzające się klucze|powtarzajace sie klucze|duplikaty kluczy)\s+(?:w\s+)?(?:pliku\s+)?([^\r\n]+?)[?!]?",text.strip())
 if not m:return None
 p=m.group(1).strip().strip('"\x27')
 return p if p.lower().endswith(".json") else None
def check(source):
 count=0
 def pairs(items):
  nonlocal count
  seen=set()
  for k,_ in items:
   if k in seen:count+=1
   seen.add(k)
  return None
 def reject(c):raise ValueError("niedozwolona stała")
 try:json.loads(source,object_pairs_hook=pairs,parse_constant=reject)
 except (ValueError,RecursionError):return "Nieprawidłowa lub zbyt złożona składnia JSON; wynik powtórzeń niepotwierdzony."
 return f"Powtórzone klucze w tych samych obiektach JSON: {count}."+(" Odczytniki mogą zachować tylko ostatnią wartość." if count else "")
def run(w,path):
 return f"{path}: "+check(w.read(path))+" Nie zapisałem zmian ani nie ujawniam wartości."
