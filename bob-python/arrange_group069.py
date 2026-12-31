"""Rearrange independently supported existing group, preserving attached geometry."""
import base64,copy,math,re
from natural_chat import fold
from creative_recipe import validate_recipe
from part_edit067 import graph,EPS
from sketch_parts060 import bounds
from absolute_model064 import pack
from part_material069 import signature
from local_blender059 import current,prepare,revision
from scene_goal_facts068 import verification
from natural_composition066 import ALIASES,N
BAD="Nie zmieniłem układu grupy. Potrzebuję bieżącego własnego modelu, dokładnej nazwy ponumerowanej grupy, jednej wspólnej płaskiej powierzchni i podanego promienia lub rozstawu. Nie przemieszczam wspólnych podpór, nie dopuszczam przenikania ani zmiany oryginału."
HEAD=rf"rozmiesc (?:czesci |elementy )?grupy ([a-z0-9_-]{{1,32}}) na ([a-z0-9_-]{{1,32}})"
RING=re.compile(HEAD+rf" w okregu o promieniu ({N}) cm")
ROW=re.compile(HEAD+rf" w rzedzie wzdluz (szerokosci|glebokosci) co ({N}) cm")
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if m:=RING.fullmatch(t):return m[1],m[2],"ring",0,float(m[3].replace(",","."))/100
 if m:=ROW.fullmatch(t):return m[1],m[2],"row",0 if m[3]=="szerokosci" else 1,float(m[4].replace(",","."))/100
 return None
def need(b):
 if not b:raise ValueError(BAD)
def convert(source,cmd):
 r=validate_recipe(source);old=copy.deepcopy(r);parts=r["parts"];n=len(parts);name,ref,mode,axis,step=cmd
 need(r["name"] in ("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic") and 3<=n<=12 and .015<=step<=4)
 names={p["name"]:i for i,p in enumerate(parts)};j=names.get(ref,names.get(ALIASES.get(ref)));need(j is not None and parts[j]["shape"]=="box" and name not in names)
 ids=sorted((int(m[1]),i) for i,p in enumerate(parts) if (m:=re.fullmatch(re.escape(name)+r"_([1-9][0-9]?)",p["name"])))
 count=len(ids);need((3 if mode=="ring" else 2)<=count<=8 and [k for k,i in ids]==list(range(1,count+1)))
 roots={i for _,i in ids};need(j not in roots)
 edges=graph(r);owners={};offsets={};positions=[]
 for k,i in ids:
  need({a for a,b in edges if b==i}=={j})
  desc={i}
  while True:
   expanded=desc|{b for a,b in edges if a in desc}
   if expanded==desc:break
   desc=expanded
  need(not(desc&set(owners)) and not((desc-{i})&roots) and j not in desc)
  need(all(b not in desc or a in desc or (a,b)==(j,i) for a,b in edges))
  center=parts[j]["position"][:2];target=list(center)
  if mode=="ring":
   angle=2*math.pi*(k-1)/count;target[0]+=step*math.cos(angle);target[1]+=step*math.sin(angle)
  else:target[axis]+=(k-1-(count-1)/2)*step
  delta=[target[h]-parts[i]["position"][h] for h in (0,1)]
  for q in desc:owners[q]=i;offsets[q]=delta
  positions.append([parts[i]["name"],*target])
 need(any(abs(v)>EPS for d in offsets.values() for v in d))
 for i,d in offsets.items():
  for h in (0,1):parts[i]["position"][h]+=d[h]
 r=validate_recipe(r);need(graph(r)==edges and r["materials"]==old["materials"])
 for i,(a,b) in enumerate(zip(old["parts"],r["parts"])):
  if i not in owners:need(a==b);continue
  need(all(a[k]==b[k] for k in a if k!="position") and a["position"][2]==b["position"][2] and all(abs(b["position"][k]-a["position"][k]-offsets[i][k])<EPS for k in (0,1)))
 for label,x,y in positions:
  p=r["parts"][names[label]];need(abs(p["position"][0]-x)<EPS and abs(p["position"][1]-y)<EPS)
 return r,{"reference":parts[j]["name"],"mode":mode,"axis":axis,"spacing_m":step,"positions_m":positions,"moved":sorted(parts[i]["name"] for i in owners)}
def handle(chat,text,cmd,a):
 chat.add("user",text)
 try:
  draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None;need(draft is not None);prior=revision(a);need(prior is not None)
  old=draft["recipe"];r,e=convert(old,cmd);_,_,before,_=pack(old);r,png,archive,report=pack(r);a1,_=signature(before,old);a2,_=signature(archive,r);need(a1.keys()==a2.keys())
  for n,x in a1.items():
   y=a2[n]
   if n not in e["moved"]:need(x==y)
   else:need(all(x[k]==y[k] for k in x if k!="attrs") and all(x["attrs"][k]==y["attrs"][k] for k in ("NORMAL","TEXCOORD_0")))
  proof=verification("A",archive,r);anchor,_=prepare(chat,r);anchor["previous_sketch"]=prior;need(current(chat,anchor) is not None)
  anchor["arrange_group069"]={**e,"source_revision":prior,"artifact_sha256":proof["artifact_sha256"],"model_invoked":False}
  layout="w okręgu, zaczynając od prawej strony" if e["mode"]=="ring" else "w równym rzędzie wycentrowanym na powierzchni"
  return chat.result(f"Rozmieściłem {len(e['positions_m'])} części {layout} na {e['reference']}. Przesunąłem również ich osobno podparte elementy. Wymiary, wysokości, normalne, UV, materiały i wcześniejsze kontakty zachowane. Sprawdziłem rzeczywisty GLB i brak przenikania. ZIP zawiera nowy model i receptę. Oryginał bez zmian.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError):return chat.result(BAD)
