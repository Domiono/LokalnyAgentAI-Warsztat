"""Independent geometry and recipe checks for 3 unseen synthetic layouts."""
import io,json,struct,zipfile,math
Q="Zbuduj model 3D z ukladu: brazowa bryla blat 80x50x4 cm na wysokosci 70 cm; czarna bryla noga 5x5x70 cm pod czterema naroznikami blat odsun 3 cm; czerwony walec kubek 10x10x15 cm na srodku blat"
ROW="Zbuduj model 3D z ukladu: szara bryla baza 90x35x5 cm na ziemi; niebieska bryla stojak 12x15x40 cm w rzedzie 4 na czesci baza wzdluz x odstep 20 cm"
RING="Zbuduj model 3D z ukladu: biala bryla baza 60x60x3 cm na ziemi; czerwona kula bombka 6x6x6 cm w okregu 6 na czesci baza promien 20 cm; zolty walec srodek 10x10x25 cm na srodku baza"
BAD=Q.replace("5x5x70","5x5x60")
EXPECTED="Utworzyłem własny model z układu: 6 części"
def semantic(layout):
 if layout==Q:
  parts=[("blat",(.8,.5,.04),(0,0,.72),"rgb_784c29")]
  for k,(x,y) in enumerate(((-.345,-.195),(.345,-.195),(-.345,.195),(.345,.195)),1):
   parts.append(("noga_"+str(k),(.05,.05,.7),(x,y,.35),"rgb_171717"))
  parts.append(("kubek",(.1,.1,.15),(0,0,.815),"rgb_bb3030"))
  return parts,156,(.8,.89,.5)
 if layout==ROW:
  parts=[("baza",(.9,.35,.05),(0,0,.025),"rgb_808080")]+[("stojak_"+str(k),(.12,.15,.4),(x,0,.25),"rgb_285bb8") for k,x in enumerate((-.3,-.1,.1,.3),1)]
  return parts,60,(.9,.45,.35)
 if layout==RING:
  parts=[("baza",(.6,.6,.03),(0,0,.015),"rgb_e8e8e8")]+[("bombka_"+str(k+1),(.06,.06,.06),(.2*math.cos(2*math.pi*k/6),.2*math.sin(2*math.pi*k/6),.06),"rgb_bb3030") for k in range(6)]+[("srodek",(.1,.1,.25),(0,0,.155),"rgb_dbb52c")]
  return parts,3276,(.6,.28,.6)
 raise AssertionError(layout)
def verify(data,layout=Q):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"} and z.testzip() is None
  glb=z.read("model.glb");r=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"))
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
 exp,tri,dims=semantic(layout)
 assert report["parts"]==len(exp) and report["triangles"]==tri and all(abs(a-b)<2e-6 for a,b in zip(report["dimensions_m"],dims))
 n=struct.unpack_from("<I",glb,12)[0];doc=json.loads(glb[20:20+n]);bin_start=28+n
 assert len(doc["meshes"])==len(doc["nodes"])==len(exp)
 for i,(name,size,pos,mat) in enumerate(exp):
  p=r["parts"][i];assert p["name"]==name and p["material"]==mat
  assert all(abs(a-b)<2e-6 for a,b in zip(p["size"],size))
  assert all(abs(a-b)<2e-6 for a,b in zip(p["position"],pos))
  a=doc["accessors"][doc["meshes"][i]["primitives"][0]["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]]
  vals=[struct.unpack_from("<3f",glb,bin_start+v.get("byteOffset",0)+a.get("byteOffset",0)+j*v.get("byteStride",12)) for j in range(a["count"])]
  # GLB X right, Y up, Z=-recipe Y.
  center=[pos[0],pos[2],-pos[1]];s=[size[0],size[2],size[1]]
  for k in range(3):
   assert abs(min(p[k] for p in vals)-(center[k]-s[k]/2))<2e-6,(name,k,min(p[k] for p in vals),center,s)
   assert abs(max(p[k] for p in vals)-(center[k]+s[k]/2))<2e-6,(name,k,max(p[k] for p in vals),center,s)
 return r
