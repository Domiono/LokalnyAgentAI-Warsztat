"""Place a copy of an existing named part at an explicit horizontal offset."""
import re,math
from copy import deepcopy
from creative_recipe import validate_recipe
from natural_chat import fold
from local_blender059 import current,prepare,revision
from sketch_preview059 import latest,present,EMPTY,INVALID
from sketch_renderer059 import render
from sketch_parts060 import bounds,NUM
from sketch_resize060 import overlap,EPS
HELP="Podaj część, nową nazwę i odległość, np. „Powiel część noga szkicu 3D jako noga2 20 cm w prawo”."
BAD="Nie powieliłem części: nie potwierdziłem wolnego miejsca, podparcia lub poprawnej nazwy i odległości."
PAT=re.compile(r"(?:powiel|skopiuj) czesc ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d jako ([a-z0-9_-]{1,36}) "+NUM+r"\s*(mm|cm|m) (w prawo|w lewo|do przodu|do tylu)")
DIRECTIONS={"w prawo":(1,0),"w lewo":(-1,0),"do przodu":(0,-1),"do tylu":(0,1)}
def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?")
    m=PAT.fullmatch(t)
    if m:return m.groups()
    if t.startswith(("powiel czesc ","skopiuj czesc ")) and "szkicu 3d" in t:return ("help",)
    return None

def flat(p):
    return p["shape"] in ("box","cylinder") and not any(abs(v)>EPS for v in p["rotation"])

def check_placement(p,others):
    b=bounds(p);z=b[2][0]
    if z<-EPS:raise ValueError(BAD)
    grounded=abs(z)<=EPS
    for other in others:
        ob=bounds(other)
        if all(overlap(q,r)>EPS for q,r in zip(b,ob)):raise ValueError(BAD)
        if not flat(other) or abs(ob[2][1]-z)>EPS:continue
        # Require entire conservative footprint on a planar support, not
        # mere AABB overlap. Bevel margins prevent edge overhang.
        ox,oy,_=other["position"];hx=other["size"][0]/2-other["bevel"];hy=other["size"][1]/2-other["bevel"]
        if hx<=EPS or hy<=EPS:continue
        if other["shape"]=="box":
            grounded |= b[0][0]>=ox-hx-EPS and b[0][1]<=ox+hx+EPS and b[1][0]>=oy-hy-EPS and b[1][1]<=oy+hy+EPS
        else:
            grounded |= all(((x-ox)/hx)**2+((y-oy)/hy)**2<=1+EPS for x in b[0] for y in b[1])
    if not grounded:raise ValueError(BAD)

def cloned(source,name,newname,dist,direction):
    result=deepcopy(validate_recipe(source))
    if not math.isfinite(dist) or not .001<=dist<=4 or direction not in DIRECTIONS or not re.fullmatch(r"[a-z0-9_-]{1,36}",newname):raise ValueError(BAD)
    matches=[p for p in result["parts"] if p["name"].casefold()==name.casefold()]
    if len(matches)!=1 or not flat(matches[0]) or any(p["name"].casefold()==newname.casefold() for p in result["parts"]):raise ValueError(BAD)
    p=deepcopy(matches[0]);p["name"]=newname
    dx,dy=DIRECTIONS[direction];p["position"][0]+=dx*dist;p["position"][1]+=dy*dist
    check_placement(p,result["parts"])
    result["parts"].append(p)
    return validate_recipe(result)
def handle(chat,command):
    if command==("help",):return chat.result(HELP)
    old=latest(chat.db)
    if old is None:return chat.result(EMPTY)
    draft=current(chat,old);prior=revision(old)
    if not draft or not prior:return chat.result(INVALID)
    name,newname,n,unit,direction=command
    try:
        dist=float(n.replace(",",".")) / {"mm":1000,"cm":100,"m":1}[unit]
        after=cloned(draft["recipe"],name,newname,dist,direction)
        png=render(after,"studio");anchor,_=prepare(chat,after);anchor["previous_sketch"]=prior
        if not current(chat,anchor):return chat.result(INVALID)
        return present(chat,f"Powieliłem część {name} jako {newname}, {n} {unit} {direction.replace('tylu','tyłu')}. Zachowałem pozostałe części i materiał. Części: "+", ".join(p["name"] for p in after["parts"])+".",anchor,png)
    except (ValueError,TypeError,KeyError,OSError):return chat.result(BAD)
