"""Remove an explicitly named independent mounted subtree, never files."""
import base64,copy,re
from natural_chat import fold
from creative_recipe import validate_recipe
from part_edit067 import graph
from part_material069 import signature
from absolute_model064 import pack
from local_blender059 import current,prepare,revision
from scene_goal_facts068 import verification
BAD="Nie odłączyłem zespołu. Wskaż bieżący własny model i dokładną nazwę części wraz z elementami na niej. Nie usuwam całości ani części zależnych od wspólnej podpory poza zespołem. Oryginał zachowany."
P=re.compile(r"(?:usun|odlacz|wyjmij) (?:czesc|element|zespol) ([a-z0-9_-]{1,32}) wraz z (?:elementami|czesciami) (?:na niej|na nim|opartymi na niej|opartymi na nim)(?: z modelu)?")
def request(text):
 m=P.fullmatch(" ".join(fold(text).split()).rstrip(" .!?"))
 return m[1] if m else None
def need(b):
 if not b:raise ValueError(BAD)
def convert(source,name):
 r=validate_recipe(source);old=copy.deepcopy(r);parts=r["parts"];n=len(parts)
 need(r["name"] in ("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic") and 2<=n<=12)
 names={p["name"]:i for i,p in enumerate(parts)};i=names.get(name);need(i is not None)
 edges=graph(r);desc={i}
 while True:
  expanded=desc|{b for a,b in edges if a in desc}
  if expanded==desc:break
  desc=expanded
 need(1<len(desc)<n)
 # The explicitly selected root can be attached to a retained support;
 # descendants shared by another existing support must never disappear.
 need(all(b not in desc or a in desc or b==i for a,b in edges))
 kept=[k for k in range(n) if k not in desc];mapping={old:new for new,old in enumerate(kept)};expected={(mapping[a],mapping[b]) for a,b in edges if a in mapping and b in mapping}
 r["parts"]=[copy.deepcopy(parts[k]) for k in kept]
 for j,k in enumerate(kept):
  if j!=k and "uv_phase_index" not in r["parts"][j]:r["parts"][j]["uv_phase_index"]=k
 used={p["material"] for p in r["parts"]};r["materials"]=[m for m in r["materials"] if m["id"] in used]
 r=validate_recipe(r);need(graph(r)==expected and all({x:y for x,y in p.items() if x!="uv_phase_index"}=={x:y for x,y in old["parts"][k].items() if x!="uv_phase_index"} and p.get("uv_phase_index",j)==old["parts"][k].get("uv_phase_index",k) for j,(k,p) in enumerate(zip(kept,r["parts"]))) and r["materials"]==[m for m in old["materials"] if m["id"] in used])
 return r,{"root":name,"removed":[parts[k]["name"] for k in sorted(desc)],"retained":[parts[k]["name"] for k in kept]}
def handle(chat,text,cmd,a):
 chat.add("user",text)
 try:
  draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None;need(draft is not None);prior=revision(a);need(prior is not None)
  old=draft["recipe"];r,e=convert(old,cmd);_,_,before,_=pack(old);r,png,archive,report=pack(r);a1,_=signature(before,old);a2,_=signature(archive,r);need(set(a2)==set(e["retained"]) and all(a1[k]==v for k,v in a2.items()));proof=verification("A",archive,r)
  anchor,_=prepare(chat,r);anchor["previous_sketch"]=prior;need(current(chat,anchor) is not None);anchor["remove_branch069"]={**e,"source_revision":prior,"artifact_sha256":proof["artifact_sha256"],"model_invoked":False}
  return chat.result(f"Odłączyłem z modelu zespół {e['root']}: {', '.join(e['removed'])}. Zachowałem położenia, geometrię, UV, materiały i kontakty pozostałych części. Nowy GLB i edytowalna recepta w ZIP. Oryginał bez zmian; nie usuwam plików. To kontrola geometrii, nie ocena nośności.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError):return chat.result(BAD)
