"""Local-first actual GLB for validated civilian presets; render is optional."""
import base64,io,json,zipfile,re
from creative_intent import fold
from creative_recipe import validate_recipe
from sketch_glb060 import build
from sketch_renderer059 import render
from glb_scene060 import inspect
from local_blender059 import prepare,current
BAD="Nie udało się utworzyć lokalnego GLB. Niczego nie wysyłam do GitHuba; spróbuj ponownie z jednym prostym modelem."
def explicit_render(text):
 # A requested render is different from merely creating geometry.
 return bool(re.search(r"\b(?:render\w*|wizualizacj\w*|w blenderze)\b",fold(text)))
def pack(recipe):
 r=validate_recipe(recipe);glb=build(r);png=render(r,"studio");m={}
 inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]<=0 or m["triangles"]>20000 or m["instances"]!=len(r["parts"]):raise ValueError(BAD)
 report={"dimensions_m":m["dims"],"triangles":m["triangles"],"parts":len(r["parts"]),"materials":len(r["materials"]),"preview":"local_sketch","notes":"Parametric geometry, independent meshes, procedural colour textures; no load-bearing or photorealism claim"}
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("recipe.json",json.dumps(r,ensure_ascii=False));z.writestr("report.json",json.dumps(report))
 return r,png,out.getvalue(),report
def present(chat,recipe,description):
 try:
  r,png,archive,report=pack(recipe)
  anchor,_=prepare(chat,r)
  if not current(chat,anchor):return chat.result(BAD)
  prefix="Krzesło 3D z oparciem. " if r["name"]=="chair" else ""
  answer=prefix+description+f" Utworzyłem rzeczywisty GLB lokalnie: {report['parts']} części, {report['triangles']} trójkątów. Pobierz ZIP z modelem i edytowalną receptą. To lokalny szkic z prostymi teksturami, nie fotorealistyczny render. Nie potrzebujesz GitHuba ani folderu projektu."
  return chat.result(answer,anchor=anchor,recipe=r,tool="model3d",photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError):return chat.result(BAD)
