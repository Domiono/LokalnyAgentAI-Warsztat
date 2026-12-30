"""Rotate a named non-supporting box about vertical Z, conservative fit."""
import re,math
from copy import deepcopy
from creative_recipe import validate_recipe
from natural_chat import fold
from local_blender059 import current,prepare,revision
from sketch_preview059 import latest,present,EMPTY,INVALID
from sketch_renderer059 import render
from sketch_parts060 import bounds,NUM
from sketch_resize060 import overlap,EPS
from sketch_clone061 import flat
from sketch_edit059 import _same
BAD="Nie obróciłem części: nie potwierdziłem wolnego miejsca, pełnego podparcia lub braku obciążenia przez inną bryłę."
HELP="Podaj nazwę części i kąt, np. „Obróć część deska szkicu 3D o 45 stopni wokół pionu”."
PAT=re.compile(r"(?:obroc|przekrec) czesc ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d o (-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)\s*(?:stopni|stopnie|°)(?: wokol pionu)?")
def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?");m=PAT.fullmatch(t)
    if m:return m.groups()
    if t.startswith(("obroc czesc ","przekrec czesc ")) and "szkicu 3d" in t:return ("",)
    return None
def yaw_bounds(p):
    x,y,z=p["size"];r=math.radians(p["rotation"][2]);c,s=abs(math.cos(r)),abs(math.sin(r))
    half=((c*x+s*y)/2,(s*x+c*y)/2,z/2)
    return [(v-h,v+h) for v,h in zip(p["position"],half)]
def wrap(n):return (n+180)%360-180
def rotated(source,name,delta):
    result=deepcopy(validate_recipe(source))
    if not math.isfinite(delta) or not .01<=abs(delta)<=180:raise ValueError(BAD)
    hit=[p for p in result["parts"] if p["name"].casefold()==name.casefold()]
    if len(hit)!=1:raise ValueError(BAD)
    p=hit[0]
    if p["shape"]!="box" or any(abs(v)>EPS for v in p["rotation"][:2]):raise ValueError(BAD)
    original=yaw_bounds(p);others=[q for q in result["parts"] if q is not p]
    for q in others:
        box=bounds(q)
        if abs(box[2][0]-original[2][1])<=EPS and all(overlap(original[i],box[i])>EPS for i in (0,1)):raise ValueError(BAD)
    p["rotation"][2]=wrap(p["rotation"][2]+delta);b=yaw_bounds(p);z=b[2][0]
    if z<-EPS:raise ValueError(BAD)
    grounded=abs(z)<=EPS
    for other in others:
        ob=bounds(other)
        if all(overlap(a,v)>EPS for a,v in zip(b,ob)):raise ValueError(BAD)
        if not flat(other) or abs(ob[2][1]-z)>EPS:continue
        ox,oy,_=other["position"];hx=other["size"][0]/2-other["bevel"];hy=other["size"][1]/2-other["bevel"]
        if min(hx,hy)<=EPS:continue
        if other["shape"]=="box":
            grounded |= b[0][0]>=ox-hx-EPS and b[0][1]<=ox+hx+EPS and b[1][0]>=oy-hy-EPS and b[1][1]<=oy+hy+EPS
        else:grounded |= all(((x-ox)/hx)**2+((y-oy)/hy)**2<=1+EPS for x in b[0] for y in b[1])
    if not grounded:raise ValueError(BAD)
    return validate_recipe(result)
def deg(x):return f"{x:.2f}".rstrip("0").rstrip(".").replace(".",",")
def difference(before,after):
    if before["name"]!=after["name"] or not _same(before["materials"],after["materials"]) or len(before["parts"])!=len(after["parts"]):return None
    changed=[i for i,(a,b) in enumerate(zip(before["parts"],after["parts"])) if not _same(a,b)]
    if len(changed)!=1:return None
    i=changed[0];a,b=before["parts"][i],after["parts"][i]
    try:
        if not _same(rotated(before,a["name"],wrap(b["rotation"][2]-a["rotation"][2])),after):return None
    except ValueError:return None
    return f"Obrócono część {a['name']} wokół pionu: {deg(a['rotation'][2])}° → {deg(b['rotation'][2])}°."
def handle(chat,command):
    if command==("",):return chat.result(HELP)
    old=latest(chat.db)
    if old is None:return chat.result(EMPTY)
    draft=current(chat,old);prior=revision(old)
    if not draft or not prior:return chat.result(INVALID)
    try:
        before=draft["recipe"];after=rotated(before,command[0],float(command[1].replace(",",".")));change=difference(before,after)
        if not change:return chat.result(INVALID)
        png=render(after,"studio");anchor,_=prepare(chat,after);anchor["previous_sketch"]=prior
        return present(chat,change+" Zachowałem pozostałe części i poprzednią wersję.",anchor,png)
    except (ValueError,TypeError,KeyError,OSError):return chat.result(BAD)
