"""One local preflight for a mobile Godot build, prioritized by actual declared blockers."""
from natural_chat import fold
from program_adapters import safe_path
import godot_startup062 as startup,godot_android_export061 as export,texture_budget054 as textures
BAD="Nie potwierdziłem projektu Godot. Wybierz folder zawierający project.godot."
def request(t):
 return " ".join(fold(t).split()).rstrip(" .!?") in ("czy projekt godot jest gotowy na telefon","sprawdz gotowosc projektu godot na telefon","sprawdz projekt godot przed wydaniem na androida")
def run(w):
 safe_path(w.root,"project.godot",{".godot"})
 out=["Kontrola projektu Godot przed wydaniem na telefon (statyczna, nie test urządzenia)."]
 try:
  detail={};body=startup.run(w,detail)
  n=len(detail["missing"])
  out.append(f"1. Start gry: {n} brakujących jawnych ścieżek."+( " Najpierw przywróć te zasoby." if n else " Nie znaleziono braków w sprawdzonym zakresie.")+(" Zakres niepełny." if detail["partial"] else ""))
  for p,uid in detail["missing"][:5]:out.append("• "+p+(" (UID wymaga potwierdzenia)" if uid else ""))
 except (OSError,ValueError,TypeError,UnicodeError):out.append("1. Start gry: odczyt niepotwierdzony.")
 try:
  p=safe_path(w.root,"export_presets.cfg",{".cfg"})
  with p.open("rb") as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError(BAD)
  data=export.parse(raw.decode("utf-8-sig"))
  ids=[i for (i,opt),v in data.items() if not opt and v.get("platform")=='"Android"']
  values=[data.get((i,True),{}).get("architectures/arm64-v8a") for i in ids]
  yes=values.count("true");no=values.count("false")
  out.append(f"2. Eksport Android: presety {len(ids)}, ARM64 włączone {yes}, wyłączone {no}, niepotwierdzone {len(ids)-yes-no}." + (" Sprawdź preset ARM64 przed budową APK." if not yes else " Co najmniej jeden preset jawnie zawiera ARM64."))
 except (OSError,ValueError,TypeError,UnicodeError):out.append("2. Eksport Android: deklaracje niepotwierdzone; sprawdź export_presets.cfg.")
 try:out.append("3. Tekstury: "+textures.run(w))
 except (OSError,ValueError,TypeError,UnicodeError):out.append("3. Tekstury: odczyt nagłówków niepotwierdzony.")
 out.append("Wniosek: to lista kontroli przed eksportem, nie potwierdzenie gotowości. Sprawdź uruchomienie, rzeczywiste FPS, pamięć i temperaturę na telefonie po naprawie blokad. Niczego nie modyfikowałem ani nie budowałem APK.")
 return "\n".join(out)
