"""Remove a named non-supporting component in the editable sketch, never files."""
import re
from copy import deepcopy
from creative_recipe import validate_recipe
from natural_chat import fold
from local_blender059 import current,prepare,revision
from sketch_preview059 import latest,present,EMPTY,INVALID
from sketch_renderer059 import render
from sketch_parts060 import bounds
from sketch_resize060 import overlap,EPS
from sketch_edit059 import _same
HELP="Podaj nazwę części, np. „Usuń część uchwyt ze szkicu 3D”."
BAD="Nie usunąłem części szkicu: nie istnieje, jest ostatnia lub może podpierać inną bryłę."
PAT=re.compile(r"(?:usun|wyjmij) czesc ([a-z0-9_-]{1,36}) (?:ze |z )?(?:ostatniego )?szkicu 3d")
def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?")
    m=PAT.fullmatch(t)
    if m:return (m.group(1),)
    if t.startswith(("usun czesc ","wyjmij czesc ")) and "szkicu 3d" in t:return ("",)
    return None

def removed(source,name):
    result=deepcopy(validate_recipe(source))
    parts=result["parts"]
    found=[i for i,p in enumerate(parts) if p["name"].casefold()==name.casefold()]
    if len(found)!=1 or len(parts)<=1:raise ValueError(BAD)
    i=found[0];b=bounds(parts[i])
    # Conservative bounding boxes: refuse potential touching or intersecting
    # supported geometry, including uncertain rotated components.
    for j,p in enumerate(parts):
        if j==i:continue
        q=bounds(p)
        if all(overlap(b[k],q[k])>EPS for k in (0,1)) and q[2][0]<=b[2][1]+EPS and q[2][1]>b[2][1]+EPS:raise ValueError(BAD)
    del parts[i]
    return validate_recipe(result)

def difference(before,after):
    if before["name"]!=after["name"] or not _same(before["materials"],after["materials"]) or len(before["parts"])!=len(after["parts"])+1:return None
    for p in before["parts"]:
        try:
            if _same(removed(before,p["name"]),after):return "Usunięto część "+p["name"]+"."
        except ValueError:pass
    return None
def handle(chat,command):
    if command==("",):return chat.result(HELP)
    old=latest(chat.db)
    if old is None:return chat.result(EMPTY)
    draft=current(chat,old);prior=revision(old)
    if not draft or not prior:return chat.result(INVALID)
    try:
        before=draft["recipe"];after=removed(before,command[0]);change=difference(before,after)
        if not change:return chat.result(INVALID)
        png=render(after,"studio");anchor,_=prepare(chat,after);anchor["previous_sketch"]=prior
        return present(chat,change+" Zachowałem pozostałe części i poprzednią wersję. Nie usunąłem żadnego pliku.",anchor,png)
    except (ValueError,TypeError,KeyError,OSError):return chat.result(BAD)
