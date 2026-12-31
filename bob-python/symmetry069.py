"""Non-destructive symmetric counterpart of a mounted named assembly."""
import base64,copy,re
from natural_chat import fold
from creative_recipe import validate_recipe
from part_edit067 import graph,EPS
from sketch_parts060 import bounds
from absolute_model064 import pack
from part_material069 import signature
from local_blender059 import current,prepare,revision
from scene_goal_facts068 import verification
BAD="Nie dodałem symetrycznej kopii. Potrzebuję bieżącego własnego modelu z płaskimi podporami, dokładnej nazwy części, powierzchni odniesienia i kierunku symetrii. Nie kopiuję części mających wspólną podporę poza wskazaną grupą ani brył nachodzących na oryginał. Oryginał zachowany."
P=re.compile(r"(?:skopiuj|powiel) (?:czesc|element) ([a-z0-9_-]{1,32})( wraz z (?:elementami|czesciami) (?:na niej|na nim))? symetrycznie wzgledem srodka ([a-z0-9_-]{1,32}),? wzdluz (szerokosci|glebokosci)")
ALIASES={"blatu":"blat","polki":"polka","platformy":"platforma","podstawy":"podstawa","podestu":"podest","plyty":"plyta","deski":"deska","belki":"belka"}
def request(text):
 m=P.fullmatch(" ".join(fold(text).split()).rstrip(" .!?"))
 return (m[1],bool(m[2]),m[3],0 if m[4]=="szerokosci" else 1) if m else None
def need(b):
 if not b:raise ValueError(BAD)
def convert(source,cmd):
 r=validate_recipe(source);old=copy.deepcopy(r);parts=r["parts"];n=len(parts);name,include,reference,axis=cmd
 need(r["name"] in ("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic") and 2<=n<12)
 names={p["name"]:i for i,p in enumerate(parts)}
 i=names.get(name,names.get(ALIASES.get(name)));j=names.get(reference,names.get(ALIASES.get(reference)));need(i is not None and j is not None and i!=j and parts[j]["shape"]=="box")
 edges=graph(r);need({a for a,b in edges if b==i}=={j})
 desc={i}
 while True:
  expanded=desc|{b for a,b in edges if a in desc}
  if expanded==desc:break
  desc=expanded
 need(include or len(desc)==1);need(j not in desc and n+len(desc)<=12)
 need(all(b not in desc or a in desc or (a,b)==(j,i) for a,b in edges))
 center=parts[j]["position"][axis];bref=bounds(parts[j])
 side=bounds(parts[i])[axis];need(side[1]<center-EPS or side[0]>center+EPS)
 direction=-1 if side[1]<center-EPS else 1
 # Entire assembly lies strictly on one side of the reference plane.
 need(all((bounds(parts[k])[axis][1]<center-EPS if direction<0 else bounds(parts[k])[axis][0]>center+EPS) for k in desc))
 mapping={};pairs=[]
 for k in sorted(desc):
  p=parts[k];q=copy.deepcopy(p);q["name"]=p["name"]+"_lustro";need(q["name"].casefold() not in {x.casefold() for x in names} and len(q["name"])<=32)
  q["position"][axis]=2*center-p["position"][axis]
  mapping[k]=len(parts);parts.append(q);pairs.append([p["name"],q["name"]])
 expected=edges|{(j,mapping[i])}|{(mapping[a],mapping[b]) for a,b in edges if a in desc and b in desc}
 r=validate_recipe(r);need(graph(r)==expected and r["materials"]==old["materials"] and r["parts"][:n]==old["parts"])
 for k,index in mapping.items():
  a,b=bounds(parts[k]),bounds(r["parts"][index]);need(all(abs(b[axis][v]-(2*center-a[axis][1-v]))<EPS for v in (0,1)))
  need(all(abs(a[h][v]-b[h][v])<EPS for h in range(3) if h!=axis for v in (0,1)))
 return r,{"reference":parts[j]["name"],"axis":axis,"center_m":center,"pairs":pairs}
def handle(chat,text,cmd,a):
 chat.add("user",text)
 try:
  draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None;need(draft is not None);prior=revision(a);need(prior is not None)
  old=draft["recipe"];r,e=convert(old,cmd);_,_,before,_=pack(old);r,png,archive,report=pack(r);a1,_=signature(before,old);a2,_=signature(archive,r);need(all(a2[k]==v for k,v in a1.items()));proof=verification("A",archive,r)
  for orig,new in e["pairs"]:need(a1[orig]["pbr"]==a2[new]["pbr"] and a1[orig]["image"]==a2[new]["image"] and a1[orig]["surface"]==a2[new]["surface"])
  anchor,_=prepare(chat,r);anchor["previous_sketch"]=prior;need(current(chat,anchor) is not None);anchor["symmetry069"]={**e,"source_revision":prior,"artifact_sha256":proof["artifact_sha256"],"model_invoked":False}
  return chat.result(f"Dodałem symetryczną kopię {len(e['pairs'])} części względem środka {e['reference']}. Położenia i obrysy kopii są odbite, materiały te same; orientacji wzoru tekstur nie odwracałem. Wszystkie wcześniejsze części, UV i materiały zachowane. Sprawdziłem rzeczywisty GLB, kontakty i brak przenikania. ZIP zawiera nowy model i receptę. Oryginał bez zmian.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError):return chat.result(BAD)
