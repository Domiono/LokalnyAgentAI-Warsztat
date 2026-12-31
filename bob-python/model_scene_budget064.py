"""Estimate a requested scene population from the actual preceding local GLB, not a template."""
import re,struct,zipfile,json
from natural_chat import fold
from project_model_save064 import extract
from glb_texture058 import inspect
BAD="Nie mam potwierdzonego modelu GLB z poprzedniej odpowiedzi. Najpierw utwórz model w rozmowie."
def request(text):
 t=fold(text).strip().rstrip("?! .")
 if re.fullmatch(r"czy ten model (?:3d )?nadaje sie do (?:mojej )?gry na telefon(?:ie)?",t):return (1,0)
 m=re.fullmatch(r"(?:czy|sprawdz(?: mi)?) ([1-9][0-9]{0,3}) takich modeli (?:nada sie do (?:mojej )?gry na telefon(?:ie)?|w (?:mojej )?grze na telefon(?:ie)?)(?: z budzetem ([1-9][0-9]{0,8}) trojkatow)?",t)
 return (int(m[1]),int(m[2] or 0)) if m else None
def report(archive,count,budget):
 raw,s=extract(archive)
 if s["triangles"] is None:raise ValueError(BAD)
 t={};inspect(lambda i,n:raw[i:i+n],len(raw),metrics=t)
 tri=s["triangles"]*count;pr=s["primitives"]*count
 out=[f"Sprawdziłem rzeczywisty GLB z poprzedniej odpowiedzi: {s['triangles']} trójkątów, {s['primitives']} prymitywów w jednej kopii.",
      f"{count} kopii: {tri} trójkątów, {pr} prymitywów przed odrzucaniem niewidocznych obiektów i LOD."]
 if not t["skipped"]:
  out.append(f"Tekstury z mipmapami (RGBA8): {t['mips']} B przy współdzieleniu tych samych obrazów; {t['mips']*count} B przy osobnych kopiach. To szacunek samych obrazów.")
 else:out.append("Nie potwierdziłem wszystkich tekstur; nie szacuję ich pełnej pamięci.")
 if budget:out.append(f"Budżet {budget} trójkątów: "+(f"poniżej lub równy limitowi (zapas {budget-tri})." if tri<=budget else f"przekroczony o {tri-budget}."))
 else:out.append("Bez budżetu całej sceny nie mogę potwierdzić, czy model wystarczy na telefon.")
 out.append("To nie jest pomiar FPS, pamięci GPU ani narzutów renderowania. Instancjonowanie, LOD, cienie i pozostałe obiekty wpływają na wynik. Plik pozostaje bez zmian.")
 return "\n".join(out)
def handle(chat,cmd,archive):
 try:return chat.result(report(archive,*cmd))
 except (ValueError,OSError,TypeError,KeyError,IndexError,zipfile.BadZipFile,struct.error,OverflowError):return chat.result(BAD)
