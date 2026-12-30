"""Compare two actual bounded static GLB scene geometries without rendering."""
import re
from project_audit052 import safe_label
from glb_scene060 import run as measure
BAD="Nie potwierdziłem porównania dwóch statycznych scen GLB. Wymagane dwa różne obsługiwane pliki GLB z lokalną geometrią; skiny, morph i nieobsługiwane rozszerzenia są wyłączone."
PAT=re.compile(r"(?iu)(?:porównaj|porownaj|zestaw)\s+(?:modele|sceny)\s+(?:3D\s+)?GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+(?:i|oraz|z)\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?")
def request(text):
    m=PAT.fullmatch(text.strip())
    return m.groups() if m else None
def fmt(v):return " × ".join(f"{0 if abs(x)<.0005 else x:.3f}" for x in v)
def change(a,b):
    if a==0:return "bez podstawy procentowej" if b else "bez zmian"
    delta=(b-a)*100/a
    return f"{delta:+.1f}%".replace(".",",") if b!=a else "bez zmian"
def run(w,a,b):
    if a.casefold()==b.casefold():raise ValueError(BAD)
    x={};y={};measure(w,a,metrics=x);measure(w,b,metrics=y)
    if x["triangles"] is None or y["triangles"] is None:raise ValueError(BAD)
    rows=[f"Porównanie geometrii statycznych scen GLB: {safe_label(a)} → {safe_label(b)}.",
          f"Rozmiar pliku: {x['bytes']} → {y['bytes']} B ({change(x['bytes'],y['bytes'])}).",
          f"Trójkąty w instancjach (TRIANGLES): {x['triangles']} → {y['triangles']} ({change(x['triangles'],y['triangles'])}).",
          f"Instancje siatek: {x['instances']} → {y['instances']}; prymitywy: {x['primitives']} → {y['primitives']}; używane pozycje: {x['positions']} → {y['positions']}.",
          f"Wymiary XYZ: {fmt(x['dims'])} → {fmt(y['dims'])} m.",
          f"Minimum XYZ: {fmt(x['lo'])} → {fmt(y['lo'])} m; maksimum XYZ: {fmt(x['hi'])} → {fmt(y['hi'])} m.",
          "Rzeczywiste pozycje i zakresy indeksów BIN w domyślnej scenie, bez renderowania. Nie oceniam wyglądu, jakości topologii, pamięci GPU ani FPS; oba oryginały bez zmian."]
    return "\n".join(rows)
