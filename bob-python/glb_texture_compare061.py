"""Model-free before/after budget comparison for supported embedded GLB images."""
import re
from project_audit052 import safe_label
from glb_texture058 import run as measure
from glb_compare061 import change
BAD="Nie potwierdziłem pełnego porównania tekstur GLB. Wymagane dwa różne lokalne GLB z osadzonymi, obsługiwanymi nagłówkami PNG/JPEG, bez pominiętych obrazów."
PAT=re.compile(r"(?iu)(?:porównaj|porownaj|zestaw)\s+(?:pamięć|pamiec|budżet|budzet)\s+tekstur\s+GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+(?:i|oraz|z)\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?")
def request(text):
    m=PAT.fullmatch(text.strip())
    return m.groups() if m else None
def run(w,a,b):
    if a.casefold()==b.casefold():raise ValueError(BAD)
    x={};y={};measure(w,a,x);measure(w,b,y)
    if x["skipped"] or y["skipped"]:raise ValueError(BAD)
    return "\n".join([f"Porównanie budżetu tekstur GLB: {safe_label(a)} → {safe_label(b)}.",
        f"Unikalne osadzone zakresy obrazów: {x['checked']} → {y['checked']}; powielone: {x['duplicates']} → {y['duplicates']}.",
        f"RGBA8: {x['total']} → {y['total']} B ({change(x['total'],y['total'])}).",
        f"Z pełnymi mipmapami: {x['mips']} → {y['mips']} B ({change(x['mips'],y['mips'])}).",
        "Szacunek z nagłówków PNG/JPEG, nie rzeczywista pamięć GPU ani FPS. Nie oceniam wyglądu lub jakości tekstur, nie pobieram URI i nie zmieniam plików."])
