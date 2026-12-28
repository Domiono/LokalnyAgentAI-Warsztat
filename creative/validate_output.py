"""Validate generated asset files, not user code or external URLs."""
from pathlib import Path
import json,sys
from program_adapters import inspect_glb
from creative_recipe import validate_recipe
out=Path(sys.argv[1]).resolve();recipe=validate_recipe(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
for f in ("model.glb","model.blend","preview.png","report.json"):
    p=out/f
    assert p.is_file() and not p.is_symlink() and 0<p.stat().st_size<80_000_000,f
m=json.loads((out/"report.json").read_text())
assert m["objects"]==len(recipe["parts"]) and 0<m["triangles"]<=150000
assert len(m["dimensions_m"])==3 and all(0<x<80 for x in m["dimensions_m"])
assert (out/"preview.png").read_bytes()[:8]==b"\x89PNG\r\n\x1a\n"
glb=inspect_glb(out,"model.glb")
m["glb_verified"]=glb
(out/"validated.json").write_text(json.dumps(m,indent=2))
print(json.dumps(m,indent=2))
