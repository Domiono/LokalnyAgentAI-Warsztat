"""Conservative Polish prose adapter into checked generic composition (not a category template)."""
import base64,re,copy
from natural_chat import fold
from composition_model066 import layout_recipe
from absolute_model064 import pack
from local_blender059 import prepare,current
N=r"[0-9]{1,3}(?:[.,][0-9]{1,2})?"
ID=r"[a-z0-9_-]{1,25}"
HEAD=re.compile(r"(?:zrob|stworz|zbuduj|wymodeluj|przygotuj) (?:mi )?(?:prosty |wlasny )?model 3d(?: [a-z0-9_-]+){1,6}")
ROOT=re.compile(rf"(?:niech )?({ID}) (?:to|ma byc|bedzie) (.+)")
ACT=r"(?:postaw|poloz|umiesc|ustaw|dodaj|daj)"
PLACED=re.compile(rf"(na obu|na|pod) (?:srodku )?({ID}) {ACT} (.+)")
COLOR={"bial":"biala","czarn":"czarna","szar":"szara","czerwon":"czerwona","niebiesk":"niebieska","zielon":"zielona","brazow":"brazowa","zolt":"zolta"}
MATERIAL={"drewnian":"wood","metalow":"metal","kamienn":"stone","tkaninow":"fabric"}
SHAPES={"plyta":"bryla","plyte":"bryla","plyty":"bryla","plyta":"bryla","deska":"bryla","deske":"bryla","deski":"bryla","deska":"bryla","bryla":"bryla","bryle":"bryla","bryly":"bryla","prostopadloscian":"bryla","prostopadlosciany":"bryla","noga":"bryla","nogi":"bryla","noge":"bryla","walec":"walec","walce":"walec","kula":"kula","kule":"kula","kuli":"kula","stozek":"stozek","stozki":"stozek"}
COUNTS={"dwa":2,"dwie":2,"trzy":3,"cztery":4,"piec":5,"szesc":6,"siedem":7,"osiem":8,**{str(i):i for i in range(2,9)}}
ADJ_END=r"(?:a|e|y|i|a?ego|ej|ym|ych|u)?"
DESC=re.compile(rf"(?:(\w+) )?({'|'.join(COLOR)}){ADJ_END} (?:(?:({'|'.join(MATERIAL)}){ADJ_END}) )?({'|'.join(SHAPES)})\b(?: o nazwie ({ID}))?\s*,?\s*(.+)")
DIMS=[
 (re.compile(rf"(?:o wymiarach )?({N})\s*(?:na|x|×)\s*({N})\s*(?:na|x|×)\s*({N})\s*cm"),"triple"),
 (re.compile(rf"(?:(?:o szerokosci|szerokosc) )({N}) cm,? (?:o )?(?:glebokosci|glebokosc) ({N}) cm(?:,? i|,) (?:o )?(?:wysokosci|wysokosc|grubosci|grubosc) ({N}) cm"),"triple"),
 (re.compile(rf"({N}) cm szerokosci,? ({N}) cm glebokosci(?:,? i|,) ({N}) cm (?:wysokosci|grubosci)"),"triple"),
 (re.compile(rf"(?:o )?srednic[ay] ({N}) cm(?:,? i|,) (?:o )?wysokosci ({N}) cm"),"circular"),
 (re.compile(rf"(?:o )?srednic[ay] ({N}) cm"),"sphere"),
]
GROUND=re.compile(r",?\s*(?:na ziemi|na podlodze|stoi na ziemi|lezy na ziemi)")
RAISED=re.compile(rf",?\s*(?:ze spodem|spod) ({N}) cm (?:nad ziemia|nad podloga|od ziemi|od podlogi)")
LEGS=re.compile(rf",?\s*po jednej w kazdym narozniku,? ({N}) cm od krawedzi")
ROW=re.compile(rf",?\s*w rzedzie wzdluz (szerokosci|glebokosci) co ({N}) cm")
RING=re.compile(rf",?\s*w okregu o promieniu ({N}) cm")
PAIR=re.compile(rf",?\s*(po lewej i prawej stronie|z przodu i z tylu),? ({N}) cm od krawedzi")
ALIASES={"podstawie":"podstawa","podstawy":"podstawa","podstawa":"podstawa","blacie":"blat","blatem":"blat","blatu":"blat","polce":"polka","polka":"polka","polki":"polka","platformie":"platforma","platforma":"platforma","platformy":"platforma","bokach":"boki","wspornikach":"wsporniki","slupkach":"slupki"}
HELP=("Opisz każdą część osobnym zdaniem, np. „Zrób model 3D stojaka. Podstawa to szara płyta o szerokości 60 cm, głębokości 40 cm i grubości 5 cm, na ziemi. Na podstawie postaw czerwony walec o nazwie slupek, o średnicy 12 cm i wysokości 35 cm.” Możesz podać także cztery nogi pod narożnikami, rząd, okrąg lub dwie płyty po bokach z płytą ułożoną na obu. Nie zgaduję pominiętych wymiarów ani szczegółów.")
BAD="Nie utworzyłem modelu z opisu. Sprawdź niepowtarzalne nazwy, kompletne wymiary, dopasowanie na podstawie i brak przenikania. Nie pomijam nierozpoznanych szczegółów. "+HELP
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 sentences=re.split(r"\.(?=\s|$)\s*",t)
 if len(sentences)<2 or not HEAD.fullmatch(sentences[0]) or not any(" cm" in x for x in sentences[1:]):return None
 if len(t)>1600:return ()
 rows=[];prev=None;known=set()
 for line in sentences[1:]:
  m=ROOT.fullmatch(line);root=bool(m)
  if root:name=m[1];parent=None;relation=None;body=m[2]
  else:
   m=PLACED.fullmatch(line)
   if not m:return ()
   relation,parent,body=m.groups()
   parent=prev if parent in ("niej","nim","nia") else parent if parent in known else ALIASES.get(parent,parent)
   if not parent:return ()
  m=DESC.fullmatch(body)
  if not m:return ()
  count,color,mat,word,explicit,tail=m.groups()
  count=COUNTS.get(count) if count else 1
  if count is None:return ()
  shape=SHAPES[word];name=name if root else explicit or ("noga" if word in ("nogi","noge","noga") else word)
  if root and explicit and explicit!=name:return ()
  if name in known:return ()
  dims=None
  for pat,kind in DIMS:
   q=pat.match(tail)
   if not q:continue
   rest=tail[q.end():].strip()
   if kind=="sphere" and shape!="kula":continue
   if kind=="circular" and shape not in ("walec","stozek"):continue
   dims=q.groups()
   if kind=="sphere":dims=(dims[0],)*3
   elif kind=="circular":dims=(dims[0],dims[0],dims[1])
   break
  if dims is None:return ()
  if root:
   if count!=1:return ()
   if GROUND.fullmatch(rest):kind,args="ground",()
   elif (q:=RAISED.fullmatch(rest)):kind,args="raised",q.groups()
   else:return ()
  elif relation=="pod":
   q=LEGS.fullmatch(rest)
   if count!=4 or not q:return ()
   kind,args="legs",(parent,q[1])
  elif relation=="na obu":
   if count!=1 or rest:return ()
   kind,args="bridge",(parent,)
  elif relation=="na":
   if count==1 and not rest:kind,args="top",(parent,)
   elif count==2 and (q:=PAIR.fullmatch(rest)):kind,args="pair",(parent,"x" if q[1]=="po lewej i prawej stronie" else "y",q[2])
   elif count>=2 and (q:=ROW.fullmatch(rest)):kind,args="row",(str(count),parent,"x" if q[1]=="szerokosci" else "y",q[2])
   elif count>=3 and (q:=RING.fullmatch(rest)):kind,args="ring",(str(count),parent,q[1])
   else:return ()
  else:return ()
  rows.append((COLOR[color],shape,name,*dims,kind,args,MATERIAL.get(mat,"solid")));known.add(name);prev=name if count==1 else None
 if not 2<=len(rows)<=12:return ()
 # Resolve explicit dependencies rather than requiring exact order of clauses.
 pending=list(rows);out=[];done=set()
 while pending:
  ready=next((r for r in pending if r[6] in ("ground","raised") or (r[7][0] if r[6] in ("top","legs","pair","bridge") else r[7][1]) in done),None)
  if ready is None:return ()
  out.append(ready);done.add(ready[2]);pending.remove(ready)
 return out
def build(rows):
 if not rows:raise ValueError(BAD)
 r=layout_recipe([q[:8] for q in rows])
 # Preserve independent materials even where two groups use the same named colour.
 old={m["id"]:m for m in r["materials"]};new={}
 bypart={q[2]:q[8] for q in rows}
 for p in r["parts"]:
  name=p["name"]
  group=name if name in bypart else name.rsplit("_",1)[0]
  surface=bypart[group];original=p["material"];mid=original+"_"+surface
  if mid not in new:
   m=copy.deepcopy(old[original]);m["id"]=mid;m["texture"]=surface
   if surface=="metal":m.update(metallic=.65,roughness=.4)
   elif surface!="solid":m.update(metallic=0.,roughness=.72)
   new[mid]=m
  p["material"]=mid
 r["materials"]=list(new.values());r["name"]="model_z_opisu"
 return pack(r)
def handle(chat,rows):
 if not rows:return chat.result(BAD)
 try:
  r,png,archive,report=build(rows);anchor,_=prepare(chat,r)
  if not current(chat,anchor):return chat.result(BAD)
  w,h,d=report["dimensions_m"]
  support=" Sprawdziłem wspólny poziom i pełne pokrycie obu prostokątnych podpór." if any(q[6]=="bridge" for q in rows) else ""
  return chat.result(f"Zbudowałem model z opisu: {report['parts']} części, {w*100:.1f} × {d*100:.1f} × {h*100:.1f} cm, {report['triangles']} trójkątów. Wymiary i rozmieszczenie wynikają z podanych zdań.{support} Płyty, deski i nogi to bryły prostokątne; materiały są proceduralne. Rzeczywisty GLB i edytowalna recepta w ZIP. To szkic, nie fotorealizm ani ocena nośności.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError):return chat.result(BAD)
