"""Model-free, bounded creation of new sketches from named primitive parts."""
import math
import re
from copy import deepcopy
from creative_recipe import validate_recipe
from natural_chat import fold
from local_blender059 import current, prepare, revision
from sketch_preview059 import latest, present, EMPTY, INVALID
from sketch_renderer059 import render

HELP = ("Podaj bryłę, nazwę i wymiary, np. „Zbuduj szkic 3D z bryły box podstawa 18x18x2 cm”. "
        "Potem „Dodaj do szkicu 3D walec slupek 3x3x25 cm na części podstawa”.")
BAD = "Nie zmieniłem szkicu: sprawdź nazwę, wymiary i płaską część pod spodem; nie dodaję przenikających brył."
SHAPES = {"box":"box","prostopadloscian":"box","walec":"cylinder","kula":"sphere","stozek":"cone"}
NUM = r"([0-9]{1,5}(?:[.,][0-9]{1,3})?)"
PART = r"(box|prostopadloscian|walec|kula|stozek) ([a-z0-9_-]{1,36}) (?:o wymiarach )?" + r"\s*[x×]\s*".join([NUM]*3)+r"\s*(mm|cm|m)"
START = re.compile(r"zbuduj szkic 3d z bryly "+PART)
ADD = re.compile(r"dodaj do szkicu 3d "+PART+r" na czesci ([a-z0-9_-]{1,36})")

def request(text):
    t = " ".join(fold(text).split()).rstrip(" .!?")
    for mode, pattern in (("new",START),("add",ADD)):
        m=pattern.fullmatch(t)
        if m:return (mode,*m.groups())
    if t.startswith(("zbuduj szkic 3d z bryly", "dodaj do szkicu 3d")):return ("help",)
    return None

def bounds(p):
    # Conservative box enclosing rotated primitives, used only to reject additions.
    s=p["size"]
    if any(abs(x)>1e-8 for x in p["rotation"]):
        half=[math.sqrt(sum(x*x for x in s))/2]*3
    else:half=[x/2 for x in s]
    return [(x-h,x+h) for x,h in zip(p["position"],half)]

def build(command, recipe=None):
    mode,shape,name,w,d,h,unit,*parent=command
    size=[float(x.replace(",",".")) / {"mm":1000,"cm":100,"m":1}[unit] for x in (w,d,h)]
    if not all(.015<=v<=4 for v in size):raise ValueError(BAD)
    x,y,z=0.,0.,size[2]/2
    if mode=="new":
        result={"name":"wlasny_szkic","materials":[{"id":"bazowy","color":[.35,.35,.35],"roughness":.65,"metallic":0,"texture":"solid"}],"parts":[]}
        material="bazowy"
    else:
        result=deepcopy(validate_recipe(recipe))
        if any(p["name"].casefold()==name for p in result["parts"]):raise ValueError(BAD)
        matches=[p for p in result["parts"] if p["name"].casefold()==parent[0]]
        base=matches[0] if len(matches)==1 else None
        if base is None or base["shape"] not in ("box","cylinder") or any(abs(v)>1e-8 for v in base["rotation"]):raise ValueError(BAD)
        x,y,z=base["position"];z+=(base["size"][2]+size[2])/2
        material=base["material"]
    part={"name":name,"shape":SHAPES[shape],"position":[x,y,z],"size":size,"rotation":[0.,0.,0.],"material":material,"bevel":0.}
    b=bounds(part)
    if any(all(min(a[1],v[1])-max(a[0],v[0])>1e-8 for a,v in zip(b,bounds(p))) for p in result["parts"]):raise ValueError(BAD)
    result["parts"].append(part)
    return validate_recipe(result)

def answer(recipe):
    return ("Nowy szkic z brył, bez gotowego szablonu. Części: "+", ".join(p["name"] for p in recipe["parts"])+
            ". To przybliżony podgląd; poprzednie wersje pozostają bez zmian. Możesz dodać następną bryłę na płaskiej części.")

def handle(chat,command):
    if command[0]=="help":return chat.result(HELP)
    old=latest(chat.db)
    source=None
    parent=None
    if command[0]=="add":
        if old is None:return chat.result(EMPTY)
        source=current(chat,old);parent=revision(old)
        if not source or not parent:return chat.result(INVALID)
    try:
        recipe=build(command,source["recipe"] if source else None)
        png=render(recipe,"studio")
        anchor,_=prepare(chat,recipe)
        if parent:anchor["previous_sketch"]=parent
        if not current(chat,anchor):return chat.result(INVALID)
        return present(chat,answer(recipe),anchor,png)
    except (ValueError,TypeError,KeyError,OSError):
        return chat.result(BAD)
