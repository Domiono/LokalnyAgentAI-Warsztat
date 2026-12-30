"""Move one named sketch component, with collision, support and history validation."""
import re,math
from copy import deepcopy
from creative_recipe import validate_recipe
from natural_chat import fold
from local_blender059 import current,prepare,revision
from sketch_preview059 import latest,present,EMPTY,INVALID
from sketch_renderer059 import render
from sketch_parts060 import bounds,NUM
from sketch_resize060 import overlap,EPS
from sketch_edit059 import _same,centimetres
from sketch_clone061 import flat,check_placement,DIRECTIONS
HELP="Podaj część i odległość, np. „Przesuń część noga szkicu 3D o 10 cm w prawo”."
BAD="Nie przesunąłem części: nie potwierdziłem wolnego miejsca, podparcia lub braku obciążenia przez inną bryłę."
PAT=re.compile(r"(?:przesun|przemiesc) czesc ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d o "+NUM+r"\s*(mm|cm|m) (w prawo|w lewo|do przodu|do tylu)")
def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?");m=PAT.fullmatch(t)
    if m:return m.groups()
    if t.startswith(("przesun czesc ","przemiesc czesc ")) and "szkicu 3d" in t:return ("help",)
    return None

def moved(source,name,dist,dir):
    result=deepcopy(validate_recipe(source))
    if not math.isfinite(dist) or not .001<=dist<=4 or dir not in DIRECTIONS:raise ValueError(BAD)
    hit=[p for p in result["parts"] if p["name"].casefold()==name.casefold()]
    if len(hit)!=1 or not flat(hit[0]):raise ValueError(BAD)
    p=hit[0];original=bounds(p);others=[q for q in result["parts"] if q is not p]
    # Do not move a supporting element away from a touching upper part.
    for q in others:
        box=bounds(q)
        if abs(box[2][0]-original[2][1])<=EPS and all(overlap(original[i],box[i])>EPS for i in (0,1)):raise ValueError(BAD)
    dx,dy=DIRECTIONS[dir];p["position"][0]+=dx*dist;p["position"][1]+=dy*dist
    try:check_placement(p,others)
    except ValueError:raise ValueError(BAD)
    return validate_recipe(result)
def difference(before,after):
    if before["name"]!=after["name"] or not _same(before["materials"],after["materials"]) or len(before["parts"])!=len(after["parts"]):return None
    changed=[i for i,(a,b) in enumerate(zip(before["parts"],after["parts"])) if not _same(a,b)]
    if len(changed)!=1:return None
    i=changed[0];a,b=before["parts"][i],after["parts"][i];delta=[y-x for x,y in zip(a["position"],b["position"])]
    if abs(delta[2])>EPS or (abs(delta[0])>EPS)==(abs(delta[1])>EPS):return None
    if abs(delta[0])>EPS:dist=abs(delta[0]);dir="w prawo" if delta[0]>0 else "w lewo"
    else:dist=abs(delta[1]);dir="do tylu" if delta[1]>0 else "do przodu"
    try:
        if not _same(moved(before,a["name"],dist,dir),after):return None
    except ValueError:return None
    return "Przesunięto część "+a["name"]+" o "+centimetres(dist)+" cm "+dir.replace("tylu","tyłu")+"."
def handle(chat,command):
    if command==("help",):return chat.result(HELP)
    old=latest(chat.db)
    if old is None:return chat.result(EMPTY)
    draft=current(chat,old);prior=revision(old)
    if not draft or not prior:return chat.result(INVALID)
    name,n,unit,dir=command
    try:
        dist=float(n.replace(",",".")) / {"mm":1000,"cm":100,"m":1}[unit];before=draft["recipe"];after=moved(before,name,dist,dir)
        change=difference(before,after)
        if not change:return chat.result(INVALID)
        png=render(after,"studio");anchor,_=prepare(chat,after);anchor["previous_sketch"]=prior
        return present(chat,change+" Zachowałem pozostałe części i poprzednią wersję.",anchor,png)
    except (ValueError,TypeError,KeyError,OSError):return chat.result(BAD)
