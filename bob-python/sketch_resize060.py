"""Specific part resizing with a stable lower face and conservative fit checks."""
import math,re
from copy import deepcopy
from creative_recipe import validate_recipe
from natural_chat import fold
from local_blender059 import current,prepare,revision
from sketch_preview059 import latest,present,EMPTY,INVALID
from sketch_renderer059 import render
from sketch_parts060 import bounds,NUM
from sketch_edit059 import _same,centimetres

HELP="Podaj nazwę części i trzy wymiary, np. „Zmień wymiary części uchwyt szkicu 3D na 16x5x3 cm”."
BAD="Nie zmieniłem części: nie potwierdziłem stabilnego podparcia, wolnego miejsca lub prawidłowych wymiarów."
PAT=re.compile(r"(?:zmien|ustaw) wymiary czesci ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d na "+r"\s*[x×]\s*".join([NUM]*3)+r"\s*(mm|cm|m)")
EPS=1e-8

def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?")
    m=PAT.fullmatch(t)
    if m:return m.groups()
    if t.startswith(("zmien wymiary czesci ","ustaw wymiary czesci ")) and "szkicu 3d" in t:return ("help",)
    return None

def overlap(a,b):
    return min(a[1],b[1])-max(a[0],b[0])

def resized(source,name,size):
    after=deepcopy(validate_recipe(source))
    if len(size)!=3 or not all(type(v) in (float,int) and math.isfinite(v) and .015<=v<=4 for v in size):raise ValueError(BAD)
    matches=[p for p in after["parts"] if p["name"].casefold()==name.casefold()]
    if len(matches)!=1:raise ValueError(BAD)
    part=matches[0]
    if part["shape"] not in ("box","cylinder") or any(abs(v)>EPS for v in part["rotation"]) or part["bevel"]>min(size)*.45:raise ValueError(BAD)
    if _same(part["size"],size):raise ValueError("Część ma już te wymiary.")
    original=bounds(part);z0=original[2][0]
    if z0 < -EPS:raise ValueError(BAD)
    part["size"]=list(size);part["position"][2]=z0+size[2]/2
    new=bounds(part)
    supported=abs(z0)<=EPS
    for other in after["parts"]:
        if other is part:continue
        b=bounds(other)
        if all(overlap(q,r)>EPS for q,r in zip(new,b)):raise ValueError(BAD)
        # Refuse changes to a part carrying another part: fixed neighboring
        # geometry would otherwise float when this part becomes shorter.
        if abs(b[2][0]-original[2][1])<=EPS and all(overlap(original[i],b[i])>EPS for i in (0,1)):raise ValueError(BAD)
        if (abs(b[2][1]-z0)<=EPS and other["shape"] in ("box","cylinder")
                and not any(abs(v)>EPS for v in other["rotation"])):
            # An actual central contact patch remains when the selected part
            # is above the support centreline, not merely intersecting AABBs.
            dx=part["position"][0]-other["position"][0];dy=part["position"][1]-other["position"][1]
            hx=other["size"][0]/2-other["bevel"];hy=other["size"][1]/2-other["bevel"]
            if hx>EPS and hy>EPS and ((other["shape"]=="box" and abs(dx)<hx and abs(dy)<hy)
                or (other["shape"]=="cylinder" and (dx/hx)**2+(dy/hy)**2<1)):supported=True
    if not supported:raise ValueError(BAD)
    return validate_recipe(after)

def difference(before,after):
    if before["name"]!=after["name"] or not _same(before["materials"],after["materials"]) or len(before["parts"])!=len(after["parts"]):return None
    changed=[i for i,(a,b) in enumerate(zip(before["parts"],after["parts"])) if not _same(a,b)]
    if len(changed)!=1:return None
    i=changed[0];a,b=before["parts"][i],after["parts"][i]
    try:
        if not _same(resized(before,a["name"],b["size"]),after):return None
    except ValueError:return None
    return "Zmieniono wymiary części "+a["name"]+" z "+dimension(a["size"])+" na "+dimension(b["size"])+"."

def dimension(size):return " × ".join(centimetres(v) for v in size)+" cm"

def handle(chat,command):
    if command==("help",):return chat.result(HELP)
    old=latest(chat.db)
    if old is None:return chat.result(EMPTY)
    draft=current(chat,old);prior=revision(old)
    if not draft or not prior:return chat.result(INVALID)
    name,w,d,h,unit=command
    size=[float(v.replace(",",".")) / {"mm":1000,"cm":100,"m":1}[unit] for v in (w,d,h)]
    try:
        before=draft["recipe"];after=resized(before,name,size)
        change=difference(before,after)
        if not change:return chat.result(INVALID)
        png=render(after,"studio");anchor,_=prepare(chat,after);anchor["previous_sketch"]=prior
        return present(chat,change+" Zachowałem pozostałe części i poprzednią wersję. To przybliżony szkic.",anchor,png)
    except ValueError as e:return chat.result(str(e))
    except (OSError,KeyError,TypeError):return chat.result(BAD)
