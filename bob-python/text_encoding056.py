"""Read-only byte-level text encoding/newline diagnosis, bounded and no content disclosure."""
import re
from project_audit052 import read_bytes
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:kodowanie|zakończenia\s+wierszy|zakonczenia\s+wierszy)\s+(?:w\s+)?pliku\s+([A-Za-z0-9_./-]{1,160}\.(?:txt|json|gd|py|js|ts|md|html|css|yaml|yml|toml|java|kt|cpp|h|c|cs))[?!]?",text.strip())
 return m[1] if m else None
def report(raw):
 if len(raw)>80000:raise ValueError("limit")
 if raw.startswith((b'\xff\xfe\x00\x00',b'\x00\x00\xfe\xff')):return "Rozpoznano BOM UTF-32; ten format nie jest obsługiwany w tej kontroli. Niczego nie zmieniłem."
 encoding,skip,label="utf-8",0,"UTF-8 bez BOM"
 for marker,enc,name in [(b'\xef\xbb\xbf',"utf-8","UTF-8 z BOM"),(b'\xff\xfe',"utf-16-le","UTF-16 LE z BOM"),(b'\xfe\xff',"utf-16-be","UTF-16 BE z BOM")]:
  if raw.startswith(marker):encoding,skip,label=enc,len(marker),name;break
 try:s=raw[skip:].decode(encoding,errors="strict")
 except UnicodeError:return "Nie potwierdziłem poprawnego "+label+". Nie zgaduję innego kodowania. Niczego nie zmieniłem."
 if '\x00' in s:return "Wykryto znak NUL; plik może być binarny lub w innym kodowaniu. Nie potwierdziłem tekstu. Niczego nie zmieniłem."
 crlf=s.count("\r\n");lf=s.count("\n")-crlf;cr=s.count("\r")-crlf
 mix=sum(n>0 for n in (crlf,lf,cr))>1
 return f"Kodowanie: {label} (poprawne dekodowanie; ASCII to podzbiór UTF-8).\nZakończenia wierszy: CRLF {crlf}, LF {lf}, CR {cr}." +(" Mieszane zakończenia wierszy mogą powodować niepotrzebne zmiany w Git." if mix else "")+("\nOstatni wiersz nie ma zakończenia." if s and not s.endswith(("\r","\n")) else "")+"\nOdczyt bajtów lokalnie, bez wyświetlania treści, zmiany lub wysyłania pliku."
def run(w,path):
 safe_path(w.root,path)
 return report(read_bytes(w,path))
