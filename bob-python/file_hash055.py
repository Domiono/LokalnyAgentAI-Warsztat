"""Explicit local file SHA-256 verification; streaming, no upload."""
import re,hashlib
from program_adapters import safe_path
LIMIT=64*1024*1024
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|oblicz|podaj)\s+(?:sumę\s+|sume\s+)?SHA-?256\s+(?:w\s+)?pliku\s+([A-Za-z0-9_./-]{1,160})(?:\s+(?:z|oczekiwana)\s+([a-f0-9]{64}))?[?!]?",text.strip())
 return (m[1],m[2].lower() if m[2] else None) if m else None
def report(stream,expected=None):
 h=hashlib.sha256();n=0
 while True:
  block=stream.read(65536)
  if not block:break
  n+=len(block)
  if n>LIMIT:raise ValueError("limit")
  h.update(block)
 digest=h.hexdigest()
 return f"SHA-256 ({n} B): {digest}"+(("\nZgodna z podaną sumą." if digest==expected else "\nNIEZGODNA z podaną sumą.") if expected else "")+"\nOdczyt lokalny; nie wysłałem ani nie zmieniłem pliku. Zgodność sumy nie potwierdza bezpieczeństwa pliku."
def run(w,path,expected):
 p=safe_path(w.root,path)
 if p.stat().st_size>LIMIT:raise ValueError("limit")
 with p.open('rb') as f:return report(f,expected)
