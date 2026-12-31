"""Contextual repair from a real recent startup diagnosis, with freshness guards."""
from natural_chat import fold
from asset_repair061 import valid_rel
from asset_autolocate061 import run as locate
from startup_triage064 import run
BAD="Nie przygotowałem poprawki. Muszę nadal potwierdzić dokładnie ten brakujący zasób startowy, jedno odwołanie i jedną ścieżkę zastępczą. Sprawdź diagnozę ponownie."
def request(text,a):
 return isinstance(a,dict) and a.get("kind")=="project_read" and a.get("scope")=="startup_triage064" and " ".join(fold(text).split()).rstrip(" .!?") in ("napraw to","popraw to","zrob to","napraw ten blad","przygotuj poprawke")
def recheck(w,asset):
 target={}
 run(w,"follow",target)
 if not valid_rel(asset) or target.get("asset")!=asset:raise ValueError(BAD)
def handle(chat,a):
 w=chat.s.w
 if w.pending or w.groups:return chat.result("Najpierw zatwierdź lub odrzuć poprzednią poprawkę.")
 try:
  if a.get("project")!=chat.project_key():raise ValueError(BAD)
  asset=a.get("triage_asset064")
  if not isinstance(asset,str):raise ValueError(BAD)
  recheck(w,asset);p,old,new,line=locate(w,asset)
  try:recheck(w,asset)
  except Exception:
   del w.pending[p["proposal"]];raise
  w.pending[p["proposal"]]["triage_repair064"]=asset
  return chat.result(f"Ponownie sprawdziłem problem startowy. Przygotowałem zmianę w {p['path']}, wiersz {line}: res://{old} → res://{new}. Zatwierdź zapis; nie uruchomiłem gry.")
 except (OSError,ValueError,TypeError,KeyError,UnicodeError):return chat.result(BAD)
