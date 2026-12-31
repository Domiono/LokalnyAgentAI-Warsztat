"""Measure the exact current GLB artifact, not a recipe or a remembered answer."""
import hashlib,re,json,struct,zipfile
from natural_chat import fold
from project_model_save064 import extract
from artifact_photo import MAX_ZIP
from local_blender059 import current
MISSING="Nie potwierdziłem modelu GLB z tej rozmowy. Najpierw utwórz lub otwórz jego wynik; nie zgaduję parametrów."
RECIPE="To recepta albo szkic, a nie potwierdzony plik GLB. Najpierw utwórz model; nie zgaduję jego parametrów."
LIMIT="To odczyt statycznej sceny GLB z rozmowy, nie test działania w grze, płynności ani fotorealizmu."
KINDS=("local_model","local_blender","local_blender_pbr","model_metrics066")
def request(text):
 if not isinstance(text,str) or len(text)>160:return None
 t=" ".join(fold(text).split()).rstrip(" .!?")
 t=re.sub(r"^(?:(?:a|to|dobrze|ok)[, ]+)+","",t)
 subj=r"(?:ten model(?: 3d)?|model|ten glb|ta siatka)"
 if re.fullmatch(r"(?:ile (?:ma|jest) (?:trojkatow|polygonow|poligonow)|ile (?:trojkatow|polygonow|poligonow) ma(?: "+subj+r")?|ile (?:trojkatow|polygonow|poligonow) (?:w|ma) (?:tym modelu|ten model)|jaka (?:jest )?liczba trojkatow(?: tego modelu)?)",t):return "tri"
 if re.fullmatch(r"(?:jakie (?:ma|sa) wymiary|jakie wymiary ma(?: "+subj+r")?|jak duzy jest(?: "+subj+r")?|podaj wymiary(?: tego modelu)?)",t):return "dims"
 if re.fullmatch(r"(?:ile (?:ma|jest) (?:tekstur|materialow)|ile (?:tekstur|materialow) ma(?: "+subj+r")?|ile (?:tekstur|materialow) (?:w|ma) (?:tym modelu|ten model))",t):return "tex"
 if re.fullmatch(r"(?:ile (?:zajmuje|wazy)(?: miejsca)?(?: "+subj+r")?|jaki jest rozmiar (?:pliku|tego modelu)(?: glb)?|ile (?:bajtow|kb|mb) ma(?: "+subj+r")?)",t):return "bytes"
 if re.fullmatch(r"(?:podaj|pokaz|sprawdz) (?:parametry|metadane|statystyki) (?:tego|ostatniego) modelu(?: 3d)?",t):return "all"
 return None
def previous(chat,a):
 if isinstance(a,dict) and a.get("kind")=="local_bundle069":return None
 row=chat.db.execute("SELECT id,role FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
 if not row or row[1]!="assistant":return None
 mid=row[0]
 if isinstance(a,dict) and a.get("kind")=="model_metrics066":mid=a.get("source")
 elif isinstance(a,dict) and a.get("kind") in KINDS and "status_model_source067" in a:mid=a.get("status_model_source067")
 if type(mid) is not int:return None
 floor=chat.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
 if mid<=floor or chat.db.execute("SELECT COUNT(*) FROM chat_messages WHERE id>=?",(mid,)).fetchone()[0]>40:return None
 found=chat.db.execute("SELECT p.archive FROM chat_messages m JOIN chat_media p ON p.message_id=m.id WHERE m.id=? AND m.role='assistant' AND length(p.archive)>0 AND length(p.archive)<=?",(mid,MAX_ZIP)).fetchone()
 if not found:return None
 raw=found[0];sha=hashlib.sha256(raw).hexdigest()
 if isinstance(a,dict) and a.get("kind")=="model_metrics066" and a.get("sha")!=sha:return None
 if isinstance(a,dict) and a.get("kind") in KINDS and "status_model_source067" in a and a.get("status_model_sha067")!=sha:return None
 return raw,{"kind":"model_metrics066","source":mid,"sha":sha}
def explicit(text):
 return bool(re.search(r"\b(?:modelu?|glb|siatka|siatki)\b",fold(text)))
def handle(chat,text,cmd,a,src):
 chat.add("user",text)
 if not src:
  recipe=current(chat,a) if isinstance(a,dict) and a.get("kind") in ("local_blender","local_blender_pbr") else None
  return chat.result(RECIPE if recipe else MISSING,anchor=a if recipe else None)
 try:
  raw,m=extract(src[0]);n=struct.unpack_from("<I",raw,12)[0];doc=json.loads(raw[20:20+n])
  tri=m["triangles"];rows=[]
  if cmd in ("tri","all"):rows.append("Liczba trójkątów: "+(str(tri) if tri is not None else "niepotwierdzona dla wszystkich trybów prymitywów")+".")
  if cmd in ("dims","all"):rows.append("Wymiary sceny XYZ: "+" × ".join(f"{d*100:.2f}" for d in m["dims"])+" cm (statyczna scena).")
  if cmd in ("tex","all"):rows.append(f"Deklaracje materiałów: {len(doc.get('materials',[]))}; tekstur: {len(doc.get('textures',[]))}; obrazów: {len(doc.get('images',[]))}.")
  if cmd in ("bytes","all"):rows.append(f"Rozmiar samego pliku GLB: {len(raw)} B ({len(raw)/1024:.2f} KiB). To nie jest zużycie RAM.")
  return chat.result("\n".join(rows+[LIMIT]),anchor=src[1])
 except (ValueError,OSError,TypeError,KeyError,IndexError,struct.error,ArithmeticError,RecursionError,zipfile.BadZipFile):return chat.result(MISSING)
