"""Model-free arbitrary multi-solid layout with explicit dimensions, coordinates and colour."""
import base64, io, json, re, zipfile
from natural_chat import fold
from creative_recipe import validate_recipe
from sketch_parts060 import SHAPES, bounds
from sketch_glb060 import build as glb_build
from sketch_renderer059 import render
from local_blender059 import prepare, current
from glb_scene060 import inspect

LEAD = "zbuduj model 3d wedlug wymiarow:"
HELP = ("Podaj 2–12 nazwanych brył (maks. 8 kolorów), wymiary szerokość×głębokość×wysokość, pozycję X/Y/wysokość podstawy i kolor. "
        "Przykład: Zbuduj model 3D według wymiarów: box blat 80x50x4 cm na 0/0/70 cm kolor #784c29; "
        "box noga 5x5x70 cm na -32/-17/0 cm kolor #333333. Pozycje X/Y oznaczają środek, trzecia liczba podstawę.")
BAD = "Nie utworzyłem modelu. Sprawdź unikalne nazwy, zakres wymiarów, pozycje i brak nakładania obwiedni. Oryginały bez zmian."
N = r"[0-9]{1,4}(?:[.,][0-9]{1,2})?"
S = rf"-?{N}"
ROW = re.compile(rf"(box|prostopadloscian|walec|kula|stozek) ([a-z0-9_-]{{1,32}}) ({N})\s*[x×]\s*({N})\s*[x×]\s*({N}) cm (?:na|w pozycji) ({S})\s*/\s*({S})\s*/\s*({N}) cm kolor #?(\w{{6}})")
def request(text):
    if not isinstance(text,str):return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    if not t.startswith(LEAD):return None
    if len(t)>1600:return ()
    rows=t[len(LEAD):].strip().split(";")
    if not 2<=len(rows)<=12:return ()
    out=[]
    for row in rows:
        m=ROW.fullmatch(row.strip())
        if not m or not re.fullmatch(r"[0-9a-f]{6}",m[9]):return ()
        out.append(m.groups())
    return out

def linear(s):
    v=int(s,16)/255
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4

def recipe(rows):
    if not 2<=len(rows)<=12:raise ValueError(BAD)
    parts=[];materials={}
    def cm(v):return float(v.replace(",","."))/100
    for shape,name,w,d,h,x,y,z,color in rows:
        size=[cm(v) for v in (w,d,h)];pos=[cm(v) for v in (x,y,z)]
        if not all(.015<=v<=4 for v in size) or not(-4<=pos[0]<=4 and -4<=pos[1]<=4 and 0<=pos[2]<=4):raise ValueError(BAD)
        if pos[2]+size[2]>4 or any(abs(pos[i])+size[i]/2>4 for i in (0,1)):raise ValueError(BAD)
        ident="rgb_"+color
        if ident not in materials:materials[ident]={"id":ident,"color":[linear(color[i:i+2]) for i in (0,2,4)],"roughness":.65,"metallic":0.,"texture":"solid"}
        p={"name":name,"shape":SHAPES[shape],"size":size,"position":[pos[0],pos[1],pos[2]+size[2]/2],"rotation":[0.,0.,0.],"material":ident,"bevel":0.}
        b=bounds(p)
        if any(q["name"].casefold()==name.casefold() or all(min(a[1],v[1])-max(a[0],v[0])>1e-8 for a,v in zip(b,bounds(q))) for q in parts):raise ValueError(BAD)
        parts.append(p)
    return validate_recipe({"name":"wlasny_model_wymiarowy","materials":list(materials.values()),"parts":parts})

def build(rows):
    return pack(recipe(rows))

def pack(r):
    r=validate_recipe(r);glb=glb_build(r);png=render(r,"studio");m={}
    inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
    if m["triangles"]<=0:raise ValueError(BAD)
    report={"dimensions_m":m["dims"],"triangles":m["triangles"],"parts":len(r["parts"]),"materials":len(r["materials"]),"coordinates":"X right, Y back, Z base height in recipe; GLB Y up; independent meshes, conservative AABB overlap checked; no physics support test"}
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("recipe.json",json.dumps(r,ensure_ascii=False));z.writestr("report.json",json.dumps(report))
    return r,png,out.getvalue(),report

def handle(chat,rows):
    if not rows:return chat.result(HELP)
    try:
        r,png,archive,report=build(rows)
        anchor,_=prepare(chat,r)
        if not current(chat,anchor):return chat.result(BAD)
        answer=f"Utworzyłem własny model 3D: {report['parts']} części, kolory: {report['materials']}, {report['triangles']} trójkątów. Rzeczywisty GLB i edytowalna recepta. Podgląd uproszczony, części są osobnymi siatkami; nie sprawdzałem fizycznego podparcia. Pobierz ZIP z modelem."
        return chat.result(answer,anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
    except (ValueError,TypeError,KeyError,OSError,OverflowError):return chat.result(BAD)
