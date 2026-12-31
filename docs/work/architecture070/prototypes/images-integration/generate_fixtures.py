"""Regenerate exact test types from adjacent image prototype; no user images."""
import sys,pathlib,runpy,io
from PIL import Image
p=pathlib.Path(__file__).parent;src=(p/'../images').resolve();sys.path.insert(0,str(src))
scope=runpy.run_path(str(src/'benchmark.py'));out=p/'fixtures';out.mkdir(exist_ok=True)
(out/'valid_rgb.png').write_bytes(scope['ref']);b=io.BytesIO()
with Image.open(io.BytesIO(scope['ref'])) as im:im.convert('RGBA').save(b,format='PNG')
(out/'valid_rgba.png').write_bytes(b.getvalue())
for k,v in scope['cases'].items():(out/(k+'.png')).write_bytes(v)
