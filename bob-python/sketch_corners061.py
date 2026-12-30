"""One checked operation arranging four copies on corners of a rectangular support."""
import re,math
from copy import deepcopy
from creative_recipe import validate_recipe
from natural_chat import fold
from local_blender059 import current,prepare,revision
from sketch_preview059 import latest,present,EMPTY,INVALID
from sketch_renderer059 import render
from sketch_parts060 import bounds,NUM
from sketch_resize060 import overlap,EPS
from sketch_clone061 import flat,check_placement
from sketch_edit059 import _same,centimetres
BAD="Nie rozstawiłem części: nie potwierdziłem czterech wolnych miejsc, pełnego podparcia, nazwy lub marginesu."
HELP="Podaj część, płaską podstawę i margines, np. „Rozstaw część slupek szkicu 3D w czterech narożnikach części podstawa z marginesem 5 cm”."
PAT=re.compile(r"rozstaw czesc ([a-z0-9_-]{1,34}) (?:ostatniego )?szkicu 3d w czterech naroznikach czesci ([a-z0-9_-]{1,36}) z marginesem "+NUM+r"\s*(mm|cm|m)")
def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?");m=PAT.fullmatch(t)
    if m:return m.groups()
    if t.startswith("rozstaw czesc ") and "szkicu 3d" in t:return ("",)
    return None

def arranged(source,name,base,margin):
    r=deepcopy(validate_recipe(source));parts=r["parts"]
    if not math.isfinite(margin) or not 0<=margin<=4 or len(parts)>37:raise ValueError(BAD)
    hit=[i for i,p in enumerate(parts) if p["name"].casefold()==name.casefold()]
    support=[p for p in parts if p["name"].casefold()==base.casefold()]
    if len(hit)!=1 or len(support)!=1 or len(name)>34:raise ValueError(BAD)
    i=hit[0];p=parts[i];q=support[0]
    if p is q or not flat(p) or q["shape"]!="box" or not flat(q):raise ValueError(BAD)
    before=bounds(p);b=bounds(q);others=[o for o in parts if o is not p]
    if abs(before[2][0]-b[2][1])>EPS:raise ValueError(BAD)
    for o in others:
        box=bounds(o)
        if abs(box[2][0]-before[2][1])<=EPS and all(overlap(before[k],box[k])>EPS for k in (0,1)):raise ValueError(BAD)
    hx=q["size"][0]/2-p["size"][0]/2-margin-q["bevel"];hy=q["size"][1]/2-p["size"][1]/2-margin-q["bevel"]
    if min(hx,hy)<=EPS:raise ValueError(BAD)
    ox,oy,_=q["position"];new=[];names=[p["name"]]+[p["name"]+"_"+str(n) for n in (2,3,4)]
    if len(set(x.casefold() for x in names))!=4 or any(n.casefold()==o["name"].casefold() for n in names for o in others):raise ValueError(BAD)
    for n,(dx,dy) in enumerate(((-hx,-hy),(hx,-hy),(-hx,hy),(hx,hy))):
        item=deepcopy(p);item["name"]=names[n];item["position"]=[ox+dx,oy+dy,p["position"][2]]
        try:check_placement(item,others+new)
        except ValueError:raise ValueError(BAD)
        new.append(item)
    parts[i]=new[0];parts.extend(new[1:]);return validate_recipe(r)
def difference(before,after):
    a,b=before["parts"],after["parts"]
    if before["name"]!=after["name"] or not _same(before["materials"],after["materials"]) or len(b)!=len(a)+3:return None
    tail=b[-3:]
    if not tail[0]["name"].endswith("_2"):return None
    name=tail[0]["name"][:-2];p=next((x for x in a if x["name"]==name),None)
    first=next((x for x in b[:-3] if x["name"]==name),None)
    if not p or not first:return None
    for q in a:
        if q is p or q["shape"]!="box" or not flat(q):continue
        margin=first["position"][0]-(q["position"][0]-q["size"][0]/2+p["size"][0]/2+q["bevel"])
        if -EPS<margin<0:margin=0
        try:
            if _same(arranged(before,name,q["name"],margin),after):
                return f"Rozstawiono część {name} w czterech narożnikach {q['name']}, margines {centimetres(margin)} cm."
        except ValueError:pass
    return None
def handle(chat,command):
    if command==("",):return chat.result(HELP)
    old=latest(chat.db)
    if old is None:return chat.result(EMPTY)
    draft=current(chat,old);prior=revision(old)
    if not draft or not prior:return chat.result(INVALID)
    name,base,n,unit=command
    try:
        margin=float(n.replace(",",".")) / {"mm":1000,"cm":100,"m":1}[unit];before=draft["recipe"];after=arranged(before,name,base,margin);change=difference(before,after)
        if not change:return chat.result(INVALID)
        png=render(after,"studio");anchor,_=prepare(chat,after);anchor["previous_sketch"]=prior
        return present(chat,change+" Zachowałem materiał, inne części i poprzednią wersję.",anchor,png)
    except (ValueError,TypeError,KeyError,OSError):return chat.result(BAD)
