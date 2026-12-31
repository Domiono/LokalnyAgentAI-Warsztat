"""Append precisely described elements to a real current local model, never overwrite."""
import base64,copy,hashlib,re
from natural_chat import fold
from natural_composition066 import DESC,DIMS,ROW,COUNTS,COLOR,MATERIAL,SHAPES,ALIASES,ID,N
from relational_model065 import COLORS
from absolute_model064 import pack,linear
from creative_recipe import validate_recipe
from part_edit067 import graph,EPS
from sketch_parts060 import bounds
from part_material069 import signature,values
from scene_goal_facts068 import verification
from local_blender059 import current,prepare,revision
BAD="Nie dodałem części do modelu. Potrzebuję bieżącego własnego modelu, nazwy płaskiej powierzchni oraz kompletnego opisu nowych brył, ich wymiarów i położenia. Sprawdzam pełne podparcie i brak przenikania; oryginał zachowany."
HEAD=re.compile(rf"na (srodku )?({ID}) (?:dodaj|postaw|poloz|umiesc|ustaw) (.+)")
OFFSET=re.compile(rf",?\s*({N}) cm (w prawo|w lewo|do przodu|do tylu) od srodka")
def need(b):
 if not b:raise ValueError(BAD)
def cm(x):return float(x.replace(",","."))/100
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=HEAD.fullmatch(t)
 if not m:return None
 d=DESC.fullmatch(m[3])
 # Only claim actual explicit geometric descriptions, not generic edits or browsing.
 if not d:return None
 count=COUNTS.get(d[1]) if d[1] else 1;shape=SHAPES[d[4]];name=d[5];tail=d[6]
 if not count or not name or shape not in ("bryla","walec"):return ()
 for i,(p,_) in enumerate(DIMS[:4]):
  q=p.match(tail)
  if not q:continue
  if i==3 and shape!="walec":continue
  dims=tuple(cm(x) for x in q.groups());dims=(dims[0],dims[0],dims[1]) if i==3 else dims
  rest=tail[q.end():].strip();break
 else:return ()
 if shape=="walec" and abs(dims[0]-dims[1])>EPS:return ()
 axis=0;distance=0
 if count==1 and not rest and m[1]:pass
 elif count==1 and not m[1] and (q:=OFFSET.fullmatch(rest)):
  axis,sign={"w prawo":(0,1),"w lewo":(0,-1),"do przodu":(1,-1),"do tylu":(1,1)}[q[2]];distance=cm(q[1])*sign
 elif count>=2 and not m[1] and (q:=ROW.fullmatch(rest)):
  axis=0 if q[1]=="szerokosci" else 1;distance=cm(q[2])
 else:return ()
 return m[2],name,{"bryla":"box","walec":"cylinder"}[shape],dims,COLORS[COLOR[d[2]]],MATERIAL.get(d[3],"solid"),count,axis,distance
def convert(source,cmd):
 need(bool(cmd));r=validate_recipe(source);old=copy.deepcopy(r);parts=r["parts"];n=len(parts);parent,name,shape,dims,hexcol,surface,count,axis,dist=cmd
 need(r["name"] in ("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic") and 1<=n<n+count<=12)
 edges=graph(r);names={p["name"]:i for i,p in enumerate(parts)}
 j=names.get(parent,names.get({**ALIASES,"deski":"deska","desce":"deska","plycie":"plyta"}.get(parent)));need(j is not None and parts[j]["shape"]=="box")
 p=parts[j];b=bounds(p);need(all(.015<=v<=4 for v in dims))
 offsets=[dist] if count==1 else [(i-(count-1)/2)*dist for i in range(count)]
 need(count==1 or dist>dims[axis]+EPS)
 nw={"id":"", "color":[linear(hexcol[i:i+2]) for i in (0,2,4)],"roughness":.4 if surface=="metal" else .65 if surface=="solid" else .72,"metallic":.65 if surface=="metal" else 0.,"texture":surface}
 material=next((m["id"] for m in r["materials"] if values(m)==values(nw)),None)
 if material is None:
  ids={m["id"].casefold() for m in r["materials"]};i=1
  while "local_add_"+str(i) in ids:i+=1
  material="local_add_"+str(i);nw["id"]=material;r["materials"].append(nw)
 need(not any(re.fullmatch(re.escape(name)+r"_[1-9][0-9]?",x,re.I) for x in names))
 added=[]
 for k,offset in enumerate(offsets):
  label=name if count==1 else f"{name}_{k+1}";need(label.casefold() not in {x.casefold() for x in names} and name.casefold() not in {x.casefold() for x in names})
  pos=[*p["position"][:2],b[2][1]+dims[2]/2];pos[axis]+=offset
  q={"name":label,"shape":shape,"position":pos,"size":list(dims),"rotation":[0.,0.,0.],"material":material,"bevel":0.}
  qb=bounds(q);need(all(qb[k][0]>=b[k][0]-EPS and qb[k][1]<=b[k][1]+EPS for k in (0,1)))
  parts.append(q);added.append(label)
 r=validate_recipe(r);need(graph(r)==edges|{(j,k) for k in range(n,n+count)} and r["parts"][:n]==old["parts"] and r["materials"][:len(old["materials"])]==old["materials"])
 return r,{"support":p["name"],"added":added,"mode":"row_centered" if count>1 else "single","axis":axis,"offsets_m":offsets}
def handle(chat,text,cmd,a):
 chat.add("user",text)
 try:
  draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None;need(draft is not None);prior=revision(a);need(prior is not None)
  old=draft["recipe"];r,e=convert(old,cmd);_,_,before,_=pack(old);r,png,archive,report=pack(r);a1,_=signature(before,old);a2,_=signature(archive,r);need(all(a2[k]==v for k,v in a1.items()));proof=verification("A",archive,r)
  anchor,_=prepare(chat,r);anchor["previous_sketch"]=prior;need(current(chat,anchor) is not None);anchor["append_part069"]={**e,"source_revision":prior,"artifact_sha256":proof["artifact_sha256"],"model_invoked":False}
  return chat.result(f"Dodałem {len(e['added'])} nowych części na {e['support']}: {', '.join(e['added'])}. Zachowałem dokładne pozycje, kształty, UV i materiały wszystkich wcześniejszych części. Sprawdziłem pełne podparcie i brak przenikania. Rzeczywisty GLB i edytowalna recepta w ZIP; oryginał bez zmian. To kontrola geometrii, nie ocena nośności.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError):return chat.result(BAD)
