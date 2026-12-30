"""Non-destructive part-level surface material/colour, with shared-slot isolation."""
import re
from copy import deepcopy
from creative_recipe import validate_recipe
from natural_chat import fold
from local_blender059 import current,prepare,revision
from sketch_preview059 import latest,present,EMPTY,INVALID
from sketch_renderer059 import render
from sketch_edit059 import _same,_color,_hex

PAT=re.compile(r"(?:zmien|ustaw) (material|kolor) czesci ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d na (.+)")
SURFACES={"drewno":"wood","metal":"metal","kamien":"stone","tkanina":"fabric","tkanine":"fabric","jednolity":"solid"}
LABELS={"wood":"drewno","metal":"metal","stone":"kamień","fabric":"tkanina","solid":"jednolity"}
BAD="Nie zmieniłem części: nie rozpoznaję jej nazwy, materiału lub koloru albo brakuje wolnego miejsca na materiał."
HELP="Wpisz np. „Zmień materiał części podstawa szkicu 3D na drewno” lub „Zmień kolor części uchwyt szkicu 3D na #905020”."

def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?")
    m=PAT.fullmatch(t)
    if m:return m.groups()
    if t.startswith(("zmien material czesci ","ustaw material czesci ","zmien kolor czesci ","ustaw kolor czesci ")) and "szkicu 3d" in t:return ("help",)
    return None

def modify(source,name,kind,value):
    r=deepcopy(validate_recipe(source))
    p=[p for p in r["parts"] if p["name"].casefold()==name.casefold()]
    if len(p)!=1:raise ValueError(BAD)
    p=p[0];old=next(m for m in r["materials"] if m["id"]==p["material"])
    new=deepcopy(old)
    if kind=="material":
        if value not in LABELS:raise ValueError(BAD)
        if value==old["texture"]:raise ValueError("Część ma już ten materiał.")
        new.update(texture=value,roughness=.4 if value=="metal" else .72,metallic=.65 if value=="metal" else 0.)
    elif kind=="kolor":
        if _same(value,old["color"]):raise ValueError("Część ma już ten kolor.")
        new["color"]=value
    else:raise ValueError(BAD)
    if sum(x["material"]==old["id"] for x in r["parts"])==1:
        r["materials"][r["materials"].index(old)]=new
    else:
        if len(r["materials"])>=8:raise ValueError(BAD)
        used={m["id"].casefold() for m in r["materials"]}
        new["id"]=next("part_mat_"+str(i) for i in range(1,9) if "part_mat_"+str(i) not in used)
        r["materials"].append(new);p["material"]=new["id"]
    return validate_recipe(r)

def difference(before,after):
    if before["name"]!=after["name"] or len(before["parts"])!=len(after["parts"]):return None
    am={m["id"]:m for m in before["materials"]};bm={m["id"]:m for m in after["materials"]}
    matches=[]
    for a,b in zip(before["parts"],after["parts"]):
        if a["name"]!=b["name"]:return None
        old,new=am[a["material"]],bm[b["material"]]
        for kind,value,label in (("material",new["texture"],LABELS[new["texture"]]),("kolor",new["color"],_hex(new["color"]))):
            if (kind=="material" and old["texture"]==value) or (kind=="kolor" and _same(old["color"],value)):continue
            try:
                if _same(modify(before,a["name"],kind,value),after):matches.append(f"Zmieniono {'materiał' if kind=='material' else kind} części {a['name']} na {label}.")
            except ValueError:pass
    return matches[0] if len(matches)==1 else None

def handle(chat,command):
    if command==("help",):return chat.result(HELP)
    old=latest(chat.db)
    if old is None:return chat.result(EMPTY)
    draft=current(chat,old);prior=revision(old)
    if not draft or not prior:return chat.result(INVALID)
    kind,name,value=command
    try:
        v=SURFACES.get(value) if kind=="material" else _color(value)
        if v is None:return chat.result(BAD)
        after=modify(draft["recipe"],name,kind,v)
        change=difference(draft["recipe"],after)
        if not change:return chat.result(INVALID)
        png=render(after,"studio");anchor,_=prepare(chat,after);anchor["previous_sketch"]=prior
        return present(chat,change+" Zachowałem pozostałe części i poprzednią wersję. To przybliżony szkic materiału.",anchor,png)
    except (ValueError,TypeError,KeyError,OSError) as exc:
        # Keep user-facing error bounded and do not echo local paths.
        return chat.result(str(exc) if str(exc).startswith("Część ma już") else BAD)
