"""Model-free local goal compiler for complete, independently grounded scene facts.

No category presets, no command lookup, no remote model. Delegates actual geometry to
existing registry builders; holds any ambiguous/unsupported fact or geometry failure.
"""
import hashlib,json,re
from scene_goal_facts068 import (
 Hold,need,source,num_indices,relation,reference,count,field,axis,
 get_number,validate,assembly_build,csg_build,verification,contract,fold,
)
# Source details not represented in either registry tool must not disappear.
EXTRA_UNSUPPORTED=re.compile(r"\b(?:trojkat\w*|wielokat\w*|okragl\w*|wypukl\w*|wklesl\w*|falist\w*|krzywiz\w*|naciec\w*|skos\w*|szkl\w*|plastik\w*|gum\w*|ceramik\w*|skor\w*|marmur\w*|matow\w*|polysk\w*|blyszcz\w*|przezroczyst\w*|przeswit\w*|tekstur\w*|napisz|wyslij|opublikuj|usun|nadpisz|kup|pobierz|przeslij|uruchom|obok|na brzegu|na krawedzi|po jednej stronie)\b")
def compile_goal(text):
 need(isinstance(text,str) and not EXTRA_UNSUPPORTED.search(fold(text)),"unsupported explicit shape, material or placement detail")
 head=re.split(r"\.(?=\s|$)\s*|;\s*"," ".join(fold(text).split()).strip())[0]
 need(re.match(r"^(?:chce|chcialbym|chcialabym|potrzebuje|zamawiam|zrob|zbuduj|stworz|przygotuj|wymodeluj)\b",head) and re.search(r"\b(?:model\w*|bryl\w*)\b.*\b3d\b",head),"explicit local creation goal required")
 p=source(text);lines=["C" if p["csg"] else "A"]
 for r in p["rows"]:
  values=r["tokens"];used=set()
  def slot(v):
   i=next((k for k,x in enumerate(values,1) if k not in used and x==v),None)
   need(i is not None,"source facts conflict or are missing");used.add(i);return i
  dims=num_indices(r,("szerok","glebok","wysok|grub"))
  # A single stated diameter maps to two/three coordinates, not fabricated evidence.
  # Explicit triple dimensions have three independent source values.
  diameter=bool(re.search(r"\bsrednic\w*\b",r["text"])) and not p["csg"]
  if diameter and r["shape"] in ("walec","stozek","kula"):
   a=slot(dims[0]);ids=[a,a,a if r["shape"]=="kula" else slot(dims[2])]
  else:ids=[slot(x) for x in dims]
  i=r["i"];prior=p["rows"][:i-1]
  if p["csg"]:
   cut=bool(re.search(r"\b(?:wytnij|wyciecie|odejmij|wydraz|wybierz|wneke|otwor)\b",r["text"]))
   if i==1:
    need(not cut,"first solid operation must be positive");pos=[0]*3
   else:
    m=re.search(r"(?:od|punktu|naroznik)\s+(?:punktu )?(-?\d+(?:[.,]\d+)?)\s*/\s*(-?\d+(?:[.,]\d+)?)\s*/\s*(-?\d+(?:[.,]\d+)?)\s*cm",r["text"])
    need(m is not None,"source position must be explicit X/Y/Z");pos=[slot(get_number(x)) for x in m.groups()]
   lines.append(" ".join(map(str,[i,"CUT" if cut else "ADD",*ids,*pos])))
  else:
   kind=relation(r);c=count(r)
   if kind=="G":args=[]
   elif kind=="R":args=[slot(field(r,r"(\d+(?:[.,]\d+)?) cm (?:nad podlog|nad ziem|od ziem|od podlog)"))]
   else:
    parent=reference(r,prior)
    if kind in ("T","B"):args=[parent]
    elif kind in ("L","P"):
     v=slot(field(r,r"(\d+(?:[.,]\d+)?) cm od krawedz"))
     # In the shared operation signature the count of legs/pair is implied.
     slot(c);args=[parent,v] if kind=="L" else [parent,axis(r),v]
    elif kind in ("W","C"):
     ci=slot(c)
     if kind=="W":
      v=slot(field(r,r"(?:co|odstep(?: srodkow)?|odleglosc(?: srodkow)?)\s*(\d+(?:[.,]\d+)?) cm"));args=[ci,parent,axis(r),v]
     else:
      v=slot(field(r,r"promien\w*\s*(\d+(?:[.,]\d+)?) cm"));args=[ci,parent,v]
    else:raise Hold("unsupported relation")
   lines.append(" ".join(map(str,[i,*ids,kind,*args])))
  need(used==set(range(1,len(values)+1)),"unused numeric source evidence")
 # Recheck compiled plan exactly like an untrusted model proposal. This proves unique
 # source values/roles and authorized semantic action; no execution takes place here.
 mode,rows=validate(p,"\n".join(lines))
 steps=[{"id":"derive","tool":"unique_source_geometry_plan","args":{"source_sha":p["goal_sha"],"clause_count":len(p["rows"])},"effect":"local_read"},
        {"id":"build","tool":"local_assembly" if mode=="A" else "local_rectilinear_csg","args":{"rows":rows},"effect":"local_candidate"},
        {"id":"verify","tool":"inspect_local_glb","args":{"source_goal":p["goal_sha"]},"effect":"local_read"}]
 envelope=contract.build(p["goal_sha"],hashlib.sha256(b"no-project-local-candidate").hexdigest(),steps,network="none",max_steps=3)
 return p,mode,rows,envelope
def run_local_goal(text,compiled=None):
 try:
  p,mode,rows,plan=compile_goal(text) if compiled is None else compiled
  need(p["goal_sha"]==hashlib.sha256(text.encode()).hexdigest() and contract.valid_plan(plan),"local goal plan changed")
  need(plan["constraints"]["network"]=="none" and plan["steps"][1]["tool"]==("local_assembly" if mode=="A" else "local_rectilinear_csg") and contract.canonical(plan["steps"][1]["args"]["rows"])==contract.canonical(rows),"typed geometry scope changed")
 except (Hold,ValueError,TypeError,KeyError,IndexError) as e:
  return {"status":"needs_input","message":str(e),"steps":[],"method":"source_facts_only"}
 proof=[contract.step_result(plan["steps"][0],"verified",{"source_sha":p["goal_sha"],"clause_count":len(p["rows"]),"method":"unique_source_facts","model_invoked":False},"Local typed geometry plan derived and checked")]
 try:
  if mode=="A":recipe,png,archive,report=assembly_build(rows)
  else:archive,png,report=csg_build(rows);recipe=None
 except (Hold,ValueError,TypeError,KeyError,IndexError,OverflowError):
  proof.append(contract.step_result(plan["steps"][1],"needs_input",{"source_sha":p["goal_sha"]},"Exact source geometry did not pass fit/topology; no model returned."))
  return {"status":"needs_input","plan":json.loads(contract.canonical(plan)),"results":proof,"method":"source_facts_only"}
 proof.append(contract.step_result(plan["steps"][1],"verified",{"artifact_sha256":hashlib.sha256(archive).hexdigest()},"Local candidate built"))
 try:evidence=verification(mode,archive,recipe)
 except (Hold,ValueError,TypeError,KeyError,IndexError,OverflowError):
  proof.append(contract.step_result(plan["steps"][2],"failed",{"source_sha":p["goal_sha"]},"Actual model verification failed; no artifact returned."))
  return {"status":"failed","plan":json.loads(contract.canonical(plan)),"results":proof,"method":"source_facts_only"}
 evidence["model_invoked"]=False
 proof.append(contract.step_result(plan["steps"][2],"verified",evidence,"Actual local GLB geometry and materials verified"))
 return {"status":"verified","plan":json.loads(contract.canonical(plan)),"results":proof,"archive":archive,"method":"source_facts_only"}

BAD="Nie przygotowałem zweryfikowanego lokalnego modelu. Opisz jeden prosty model 3D, każdą część lub wycięcie osobnym zdaniem, z wymiarami, kolorem i położeniem. Nie zgaduję brakujących danych; oryginalnych plików nie zmieniam."
def request(text):
 if not isinstance(text,str) or len(text)>1200:return None
 t=" ".join(fold(text).split()).strip()
 lines=re.split(r"\.(?=\s|$)\s*|;\s*",t)
 if len(lines)<3 or not re.match(r"^(?:chce|chcialbym|chcialabym|potrzebuje|zamawiam|zrob|zbuduj|stworz|przygotuj|wymodeluj)\b",lines[0]) or not re.search(r"\b(?:model\w*|bryl\w*)\b.*\b3d\b",lines[0]):return None
 # Preserve proven original syntax and its own errors. Only fill a genuinely new grounded goal.
 from absolute_model064 import request as exact_absolute
 from relational_model065 import request as exact_relative
 from composition_model066 import request as exact_layout
 if any(old_request(text) is not None for old_request in (exact_absolute,exact_relative,exact_layout)):return None
 from natural_composition066 import request as old
 from solid_boolean067 import request as old_csg
 prior=old(text);prior_csg=old_csg(text)
 if prior or prior_csg:return None
 try:return compile_goal(text)
 except (Hold,ValueError,TypeError,KeyError,IndexError):
  if prior is not None or prior_csg is not None:return None
  return ()
def handle(chat,text,cmd):
 chat.add("user",text)
 if not cmd:return chat.result(BAD)
 import base64,io,zipfile
 try:
  result=run_local_goal(text,cmd)
  if result["status"]!="verified":return chat.result(BAD)
  blob=result["archive"];proof=result["results"][-1]["evidence"]
  with zipfile.ZipFile(io.BytesIO(blob)) as z:
   png=z.read("preview.png");recipe=json.loads(z.read("recipe.json")) if "recipe.json" in z.namelist() else None
  anchor={"kind":"local_chat_history"}
  if recipe is not None:
   from local_blender059 import prepare,current
   anchor,_=prepare(chat,recipe)
   if not current(chat,anchor):return chat.result(BAD)
  anchor["scene_goal068"]={"plan_sha":result["plan"]["plan_sha"],"artifact_sha256":proof["artifact_sha256"],"model_invoked":False}
  return chat.result(f"Utworzyłem zweryfikowany lokalny model 3D z celu: {proof['triangles']} trójkątów. Wykonałem plan, budowę i sprawdzenie rzeczywistej geometrii oraz materiałów. Bez użycia modelu AI, GitHuba i folderu projektu. Podgląd geometryczny, nie fotorealistyczny render. ZIP zawiera rzeczywisty GLB.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
 except (Hold,ValueError,TypeError,KeyError,IndexError,OSError,zipfile.BadZipFile):return chat.result(BAD)
