"""Simultaneous vertical constraint revision on a verified current assembled model."""
import base64,copy,hashlib,re
from natural_chat import fold
from creative_recipe import validate_recipe
from part_edit067 import graph,EPS
from sketch_parts060 import bounds
from absolute_model064 import pack
from local_blender059 import current,prepare,revision
from scene_goal_facts068 import verification
BAD="Nie zmieniłem wysokości położenia części. Potrzebuję bieżącego własnego modelu z płaskimi podparciami, nazwy części, nowej wysokości górnej powierzchni albo przesunięcia i zgody na dopasowanie podpór. Nie tracę żadnego kontaktu, nie zmieniam grubości części ani nie zgaduję wcześniejszego modelu."
# Explicit absolute or delta preposition. Keep exact source relation and direction.
P=re.compile(r"(podnies|obniz|ustaw|zmien) (?:(?:gorna powierzchnie|gore|wysokosc gornej powierzchni) )?(?:(?:czesci|czesc|elementu|element) )?([a-z0-9_-]{1,32}) (na wysokosc|na|do|o) ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm(?:,? i|,)? (dopasuj|wydluz|skroc) (?:wszystkie )?(podpory|nogi|wsporniki)( do podlogi| do ziemi)?(?:,? zachowaj grubosc|,? bez zmiany grubosci)?")
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=P.fullmatch(t)
 if not m:return None
 mode=m[3];value=float(m[4].replace(",","."))/100
 return (m[1],m[2],mode,value,m[5],m[6],bool(m[7]))
def need(b):
 if not b:raise ValueError(BAD)
def revise(source,cmd):
 r=validate_recipe(source);old=copy.deepcopy(r);parts=r["parts"]
 need(r["name"] in ("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic") and 2<=len(parts)<=12)
 action,name,mode,value,support_action,support_name,floor=cmd
 need(mode!="o" or action in ("podnies","obniz"))
 i=next((k for k,p in enumerate(parts) if p["name"]==name),None)
 if i is None:
  aliases={"blatu":"blat","blacie":"blat","polke":"polka","polki":"polka","platforme":"platforma","platformy":"platforma","podstawe":"podstawa","podstawy":"podstawa","podestu":"podest","plyte":"plyta","plyty":"plyta","deske":"deska","belke":"belka"}
  name=aliases.get(name,name);i=next((k for k,p in enumerate(parts) if p["name"]==name),None)
 need(i is not None)
 edges=graph(r);parents={j for j,k in edges if k==i};need(len(parents)>=1)
 p=parts[i];oldtop=bounds(p)[2][1];newtop=oldtop+value*(1 if action=="podnies" else -1) if mode=="o" else value
 delta=newtop-oldtop;need(abs(delta)>EPS and 0<newtop<=4)
 need((action!="podnies" and support_action!="wydluz" or delta>0) and (action!="obniz" and support_action!="skroc" or delta<0))
 descendants={i}
 while True:
  expanded=descendants|{k for j,k in edges if j in descendants}
  if expanded==descendants:break
  descendants=expanded
 need(not parents&descendants)
 for j in parents:
  part=parts[j]
  if support_name=="nogi":need(part["name"].startswith(("noga","nogi","leg")))
  elif support_name=="wsporniki":need(part["name"].startswith(("wspornik","podpor","support")))
  if floor:need(abs(bounds(part)[2][0])<=EPS)
  need(.015<=part["size"][2]+delta<=4)
  part["size"][2]+=delta;part["position"][2]+=delta/2
 for j in descendants:parts[j]["position"][2]+=delta
 r=validate_recipe(r);need(graph(r)==edges and r["materials"]==old["materials"])
 # Independently certify exact expected invariants, not only contact graph equality.
 for j,(a,b) in enumerate(zip(old["parts"],r["parts"])):
  for k in ("name","shape","material","rotation","bevel"):need(a[k]==b[k])
  need(a["size"][:2]==b["size"][:2] and a["position"][:2]==b["position"][:2])
  az,bz=bounds(a)[2],bounds(b)[2]
  if j in parents:need(abs(az[0]-bz[0])<EPS and abs(bz[1]-az[1]-delta)<EPS and abs(b["size"][2]-a["size"][2]-delta)<EPS)
  elif j in descendants:need(a["size"]==b["size"] and all(abs(v-u-delta)<EPS for u,v in zip(az,bz)))
  else:need(a==b)
 need(abs(bounds(r["parts"][i])[2][1]-newtop)<EPS)
 return r,{"target":name,"old_top_m":oldtop,"new_top_m":newtop,"delta_m":delta,"supports":sorted(parts[j]["name"] for j in parents),"moved":sorted(parts[j]["name"] for j in descendants),"contacts":sorted([parts[a]["name"],parts[b]["name"]] for a,b in edges)}
def handle(chat,text,cmd,a):
 chat.add("user",text)
 try:
  draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None;need(draft is not None)
  prior=revision(a);need(prior is not None)
  r,e=revise(draft["recipe"],cmd);r,png,archive,report=pack(r);proof=verification("A",archive,r)
  anchor,_=prepare(chat,r);anchor["previous_sketch"]=prior;need(current(chat,anchor) is not None)
  anchor["lift_support069"]={**e,"source_revision":prior,"artifact_sha256":proof["artifact_sha256"],"model_invoked":False}
  return chat.result(f"Ustawiłem górę części {e['target']} z {e['old_top_m']*100:.2f} na {e['new_top_m']*100:.2f} cm. Dopasowałem {len(e['supports'])} podpór i przesunąłem {len(e['moved'])} części wraz z wybraną. Grubości pozostałych części, materiały i wszystkie dotychczasowe kontakty zachowane. Sprawdziłem rzeczywisty GLB; ZIP zawiera nowy model i edytowalną receptę. Oryginał bez zmian; nie jest to ocena nośności.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError):return chat.result(BAD)
