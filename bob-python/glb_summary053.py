"""Model-free bounded metadata summary; never reads external URI or BIN payload."""
import re
from program_adapters import inspect_glb
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:model(?:\s+3D)?|metadane\s+modelu)\s+(?:GLB\s+)?w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?",text.strip())
 return m[1] if m else None
def report(d):
 keys=("file_bytes","meshes","primitives","vertices_referenced","triangle_count_estimate","materials","textures","skins","animations")
 values=[d.get(k) for k in keys]
 if any(type(n) is not int or n<0 or n>10**12 for n in values):raise ValueError("Niepotwierdzone metadane.")
 size,meshes,prims,verts,tris,mats,tex,skins,anims=values
 warning=" W metadanych wykryto ograniczenia lub nieprawidłowości." if d.get("warnings") else ""
 return f"GLB 2.0: {size} B; siatki: {meshes}; prymitywy: {prims}; odwołania do wierzchołków: {verts}; szacowane trójkąty: {tris}.\nMateriały: {mats}; tekstury: {tex}; skiny: {skins}; animacje: {anims}.\nZewnętrzne odwołania (ograniczony spis): {len(d.get('external_references',[]))}. Nie pobrałem URI, nie renderowałem ani nie weryfikowałem topologii. To tylko metadane JSON."+warning
def run(w,path):return report(inspect_glb(w.root,path))
