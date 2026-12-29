"""Explicit integrity check for a known local model, streaming and read-only."""
import hashlib
from pathlib import Path
from natural_chat import fold
from model_profiles import PROFILES
def requested(text):
 return fold(text).rstrip(" ?!.") in ("sprawdz plik modelu","sprawdz integralnosc modelu","czy plik modelu jest poprawny","zweryfikuj pobrany model")
def check(path,expected_size,expected_sha):
 path=Path(path)
 if not path.is_file() or path.is_symlink():return "Nie znalazłem zwykłego pliku modelu."
 before=path.stat()
 if before.st_size!=expected_size:return "Rozmiar pliku nie zgadza się z oczekiwanym. Nie sprawdzałem sumy."
 h=hashlib.sha256();n=0
 with path.open("rb") as f:
  for chunk in iter(lambda:f.read(65536),b""):
   n+=len(chunk)
   if n>expected_size:return "Plik zmienił się w czasie odczytu."
   h.update(chunk)
 after=path.stat()
 if n!=expected_size or (before.st_size,before.st_mtime_ns,before.st_ino)!=(after.st_size,after.st_mtime_ns,after.st_ino):return "Plik zmienił się w czasie odczytu."
 return "Suma SHA-256 zgodna z przypiętym modelem." if h.hexdigest()==expected_sha else "Suma SHA-256 nie zgadza się z oczekiwaną. Nie uruchamiaj tego pliku jako sprawdzonego modelu."
def run(model):
 if not getattr(model,"managed_coder",False):return "Nie mogę wskazać pliku wybranego modelu w tym trybie. Nie uruchamiam ani nie pobieram modeli."
 p=model.preferred
 profile=next((x for x in PROFILES.values() if x.filename==p.name),None)
 if profile is None:return "Nie mam przypiętej sumy SHA-256 dla wybranego pliku."
 return profile.label+": "+check(p,profile.size,profile.sha)+" Nie zmieniłem pliku, wyboru modelu ani połączenia."
