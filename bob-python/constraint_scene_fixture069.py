"""Held-out natural descriptions with derived geometric constraints, not category presets."""
import hashlib,io,json,struct,zipfile,math
from glb_texture_reduce_fixture065 import parse
from png_alpha056 import decode
Q1="Zrób mi drewniany model 3D stolika: blat 120x60 cm, grubość 4 cm, góra 75 cm nad podłogą, cztery nogi 6x6 cm pod narożnikami blatu do podłogi"
Q2="Chcę metalowy model 3D stojaka: podstawa 80x50x4 cm na ziemi; dwie płyty o nazwie boki 3 cm grubości i 45 cm wysokości na całej głębokości podstawy po lewej i prawej stronie; półka na obu bokach, taka sama szerokość i głębokość jak podstawa, grubość 4 cm; na półce postaw niebieski walec o nazwie ozdoba o średnicy 12 cm i wysokości 15 cm"
Q3="Potrzebuję model 3D podestu z kamienia: platforma 90 na 70 na 6 cm spód 43 cm nad ziemią; cztery wsporniki o nazwie podpory 9 na 8 cm pod narożnikami platformy do ziemi, odsuń 4 cm; na platformie ustaw czerwony metalowy stożek o nazwie znak o średnicy 18 cm i wysokości 24 cm"
Q4="Zbuduj drewniany model 3D regalu: podstawa 65x48x3 cm na podłodze; dwie deski o nazwie boki 4 cm grubości i 32 cm wysokości na całej szerokości podstawy z przodu i z tyłu; półka na obu bokach, taka sama szerokość i głębokość jak podstawa, grubość 3 cm; na półce dodaj kulę o nazwie ozdoba o średnicy 10 cm"
BAD1=Q1.replace("do podłogi","")
BAD2=Q1.replace("góra 75 cm","góra 3 cm")
BAD3=Q2.replace("całej głębokości","całej szerokości")
BAD4=Q2.replace("jak podstawa","jak ozdoba")
BAD5=Q3+"; dodaj ukryty napis"
CASES=[("table",Q1,True),("stand",Q2,True),("platform",Q3,True),("shelf",Q4,True),("no_height",BAD1,False),("negative_height",BAD2,False),("axis",BAD3,False),("unknown",BAD4,False),("extra",BAD5,False)]
def verify(archive,name):
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"} and z.testzip() is None
  raw=z.read("model.glb");doc,b=parse(raw);recipe=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"));assert decode(z.read("preview.png"))[:2][0]>0
 parts={}
 for node in doc["nodes"]:
  p=doc["meshes"][node["mesh"]]["primitives"][0];a=doc["accessors"][p["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]];s=v.get("byteOffset",0)+a.get("byteOffset",0)
  xyz=[struct.unpack_from("<3f",b,s+j*v["byteStride"]) for j in range(a["count"])]
  lo=[min(x[i] for x in xyz) for i in range(3)];hi=[max(x[i] for x in xyz) for i in range(3)];pbr=doc["materials"][p["material"]]["pbrMetallicRoughness"]
  im=doc["images"][doc["textures"][pbr["baseColorTexture"]["index"]]["source"]];view=doc["bufferViews"][im["bufferView"]];img=b[view["byteOffset"]:view["byteOffset"]+view["byteLength"]];assert decode(img)[:2]==(128,128)
  parts[node["name"]]=(lo,hi,pbr["metallicFactor"],pbr["roughnessFactor"],hashlib.sha256(img).hexdigest())
 def box(n,lo,hi,metal):
  a,b,m,r,_=parts[n];assert all(abs(x-y)<1e-5 for x,y in zip(a,lo)) and all(abs(x-y)<1e-5 for x,y in zip(b,hi)),(n,a,b,lo,hi);assert abs(m-metal)<1e-8 and abs(r-(.4 if metal else .72))<1e-8
 if name=="table":
  box("blat",[-.6,.71,-.3],[.6,.75,.3],0)
  for n,sx,sz in zip(("noga_1","noga_2","noga_3","noga_4"),(-1,1,-1,1),(1,1,-1,-1)):
   x=sx*.57;z=sz*.27;box(n,[x-.03,0,z-.03],[x+.03,.71,z+.03],0)
  assert len(parts)==5 and len({p[4] for p in parts.values()})==1
 elif name=="stand":
  box("podstawa",[-.4,0,-.25],[.4,.04,.25],.65);box("boki_1",[-.4,.04,-.25],[-.37,.49,.25],.65);box("boki_2",[.37,.04,-.25],[.4,.49,.25],.65);box("polka",[-.4,.49,-.25],[.4,.53,.25],.65);box("ozdoba",[-.06,.53,-.06],[.06,.68,.06],.65)
  assert len(parts)==5 and parts["ozdoba"][4]!=parts["polka"][4]
 elif name=="platform":
  box("platforma",[-.45,.43,-.35],[.45,.49,.35],0)
  for n,sx,sz in zip(("podpory_1","podpory_2","podpory_3","podpory_4"),(-1,1,-1,1),(1,1,-1,-1)):
   x=sx*.365;z=sz*.27;box(n,[x-.045,0,z-.04],[x+.045,.43,z+.04],0)
  box("znak",[-.09,.49,-.09],[.09,.73,.09],.65);assert len(parts)==6
 else:
  box("podstawa",[-.325,0,-.24],[.325,.03,.24],0);box("boki_1",[-.325,.03,.20],[.325,.35,.24],0);box("boki_2",[-.325,.03,-.24],[.325,.35,-.20],0);box("polka",[-.325,.35,-.24],[.325,.38,.24],0);box("ozdoba",[-.05,.38,-.05],[.05,.48,.05],0);assert len(parts)==5
 assert report["parts"]==len(parts)
 return {"parts":len(parts),"triangles":report["triangles"],"map_count":len({p[4] for p in parts.values()}),"dimensions_m":report["dimensions_m"],"artifact_sha":hashlib.sha256(archive).hexdigest()}
