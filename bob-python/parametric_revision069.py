"""One checked parameter revision of the immediately previous real parametric artifact."""
import base64,copy,hashlib,io,json,math,re,zipfile
from natural_chat import fold
from scene_goal_facts068 import verification
BAD="Nie zmieniłem wymiaru. Potrzebuję bezpośrednio poprzedniego, potwierdzonego modelu parametrycznego oraz wymiaru obsługiwanego przez jego konstrukcję. Nie zgaduję wcześniejszej bryły, nie pomijam ograniczeń i nie nadpisuję oryginału."
FIELDS={
 "panel":["width_m","depth_m","thickness_m","columns","rows","hole_diameter_m","material"],
 "arch":["opening_width_m","straight_height_m","radial_thickness_m","depth_m","material"],
 "helix":["inner_radius_m","width_m","angle_deg","rise_m","vertical_thickness_m","material"],
 "elbow":["clear_width_m","clear_height_m","wall_m","axis_radius_m","angle_deg","material"],
 "loft":["wall_m","sections_m","material"],
 "box":["outer_width_m","outer_depth_m","height_m","corner_radius_m","wall_m","floor_m","material"],
}
LABELS={
 "panel":{"szerokosc":0,"glebokosc":1,"grubosc plyty":2,"srednice otworow":5},
 "arch":{"szerokosc otworu":0,"wysokosc prostych bokow":1,"grubosc promieniowa":2,"glebokosc":3},
 "helix":{"promien wewnetrzny":0,"szerokosc":1,"obrot":2,"wznios":3,"grubosc pionowa":4},
 "elbow":{"szerokosc swiatla":0,"wysokosc swiatla":1,"grubosc scian":2,"promien osi":3,"kat zgiecia":4},
 "loft":{"grubosc scian":0},
 "box":{"szerokosc zewnetrzna":0,"glebokosc":1,"wysokosc":2,"promien naroznikow":3,"grubosc scian":4,"grubosc dna":5},
}
ANGLES={"obrot","kat zgiecia"};N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)";S=r"(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)"
P=re.compile(rf"(?:zmien|ustaw) ({'|'.join(sorted(set().union(*(set(x) for x in LABELS.values())),key=lambda x:-len(x)))}) (?:tego modelu |tej bryly )?(?:na|do) {N}\s*(cm|stopni|stopnie|°)")
SECTION=re.compile(rf"(?:zmien|ustaw) swiatlo przekroju ([1-8]) na {N}\s*(?:x|×|na)\s*{N} cm")
CENTER=re.compile(rf"(?:zmien|ustaw) srodek przekroju ([1-8]) na {S}\s*/\s*{S} cm")
def need(b):
 if not b:raise ValueError(BAD)
def cm(x):return float(x.replace(",","."))/100
def request(text,a):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=P.fullmatch(t)
 if m:
  # Common single-dimensional words remain with existing routes unless
  # current artifact has our explicit typed marker or user named this model.
  if m[1] in ("szerokosc","glebokosc","wysokosc") and not marker(a) and not ("tego modelu" in t):return None
  return ("field",m[1],float(m[2].replace(",","."))/(1 if m[3]!="cm" else 100),m[3])
 if m:=SECTION.fullmatch(t):return ("section",int(m[1])-1,cm(m[2]),cm(m[3]))
 if m:=CENTER.fullmatch(t):return ("center",int(m[1])-1,cm(m[2]),cm(m[3]))
 return None
def marker(a):return isinstance(a,dict) and a.get("kind")=="local_chat_history" and isinstance(a.get("parametric_revision069"),dict)
def params(kind,archive):
 need(kind in FIELDS and isinstance(archive,bytes) and 1<=len(archive)<=8*1024*1024)
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  need(set(z.namelist())=={"model.glb","preview.png","report.json"} and len(z.namelist())==3 and z.getinfo("report.json").file_size<=65536)
  report=json.loads(z.read("report.json"))
 vals=[report[k] for k in FIELDS[kind]]
 need(vals[-1] in ("solid","metal","wood","stone","fabric"))
 return vals
def anchor(kind,archive):
 return {"kind":"local_chat_history","parametric_revision069":{"shape":kind,"params":params(kind,archive),"artifact_sha256":hashlib.sha256(archive).hexdigest(),"model_invoked":False}}
def build(kind,vals):
 if kind=="arch":import arch_curve069 as m
 elif kind=="helix":import helix_ribbon069 as m
 elif kind=="elbow":import elbow_curve069 as m
 elif kind=="loft":import hollow_loft069 as m
 elif kind=="box":import rounded_box069 as m
 elif kind=="panel":import perforated_panel069 as m
 else:raise ValueError(BAD)
 a,p,r=m.build(vals);need(params(kind,a)==vals);return a,p,r,m.answer(r)
def revise(a,archive,cmd):
 need(marker(a));v=a["parametric_revision069"];kind=v.get("shape");old=v.get("params")
 need(v.get("artifact_sha256")==hashlib.sha256(archive).hexdigest() and params(kind,archive)==old)
 verification("B",archive)
 vals=copy.deepcopy(old)
 if cmd[0]=="field":
  _,label,value,unit=cmd;need(label in LABELS[kind] and ((unit!="cm")== (label in ANGLES)));vals[LABELS[kind][label]]=value
 else:
  mode,i,x,y=cmd;need(kind=="loft" and 0<=i<len(vals[1]))
  if mode=="section":vals[1][i][1:3]=[x,y]
  else:vals[1][i][3:5]=[x,y]
 need(vals!=old);blob,png,r,answer=build(kind,vals);fresh=anchor(kind,blob);fresh["parametric_revision069"]["previous_artifact_sha256"]=v["artifact_sha256"]
 return blob,png,fresh,"Zmieniłem tylko wskazany parametr modelu; pozostałe parametry i materiał zachowane. Oryginał pozostaje w czacie. "+answer
def handle(chat,text,cmd,a):
 row=chat.db.execute("SELECT c.archive FROM chat_messages m JOIN chat_media c ON c.message_id=m.id WHERE m.id=(SELECT MAX(id) FROM chat_messages) AND m.role='assistant'").fetchone()
 chat.add("user",text)
 try:
  need(row is not None and isinstance(row[0],bytes));blob,png,fresh,answer=revise(a,row[0],cmd)
  return chat.result(answer,anchor=fresh,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError,zipfile.BadZipFile):return chat.result(BAD)
