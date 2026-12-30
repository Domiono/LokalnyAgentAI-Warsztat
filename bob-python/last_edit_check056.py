"""Re-verify current bytes against the last saved existing-file correction, without undoing."""
import re
from natural_chat import fold
def requested(text):
 t=fold(text.strip()).rstrip(" ?!.")
 return bool(re.fullmatch(r"(?:czy ostatnia poprawka nadal jest w pliku|sprawdz zapis ostatniej poprawki|sprawdz czy ostatnia poprawka jest nadal zapisana|zweryfikuj ostatni zapis poprawki)",t))
def run(state):
 try:
  _,path,_,_=state.undo.candidate(state.w)
  return f"Potwierdziłem: ostatnia zapisana poprawka w pliku {path} nadal ma dokładnie zapisane bajty. Nie uruchamiałem projektu ani niczego nie zmieniłem."
 except (OSError,ValueError,TypeError):
  return "Nie potwierdziłem ostatniej zapisanej poprawki. Plik mógł się zmienić, dotyczyć innego projektu albo nie ma zachowanego potwierdzenia pojedynczej zmiany. Niczego nie zmieniłem."
