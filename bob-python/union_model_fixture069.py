"""Actual exterior geometry and material verification independent of report."""
import hashlib,io,json,math,struct,zipfile,collections
from glb_texture_reduce_fixture065 import parse
from lift_support_fixture069 import TABLE,STAND
from png_alpha056 import decode
MERGE="Połącz wszystkie części obecnego modelu w jedną szczelną bryłę, usuń wewnętrzne ściany"
BLOCK="Zbuduj model 3D według wymiarów: box podstawa 60x40x10 cm na 10/20/0 cm kolor #784c29; box lewy 10x40x25 cm na -15/20/10 cm kolor #784c29; box prawy 10x40x25 cm na 35/20/10 cm kolor #784c29; box most 60x40x5 cm na 10/20/35 cm kolor #784c29"
DISCONNECTED="Zbuduj model 3D według wymiarów: box lewy 10x10x10 cm na -20/0/0 cm kolor #784c29; box prawy 10x10x10 cm na 20/0/0 cm kolor #784c29"
MIXED=BLOCK.replace("most 60x40x5 cm na 10/20/35 cm kolor #784c29","most 60x40x5 cm na 10/20/35 cm kolor #333333")
def verify(before,after,case):
 with zipfile.ZipFile(io.BytesIO(before)) as z:
  a,ab=parse(z.read("model.glb"));recipe=json.loads(z.read("recipe.json"))
 with zipfile.ZipFile(io.BytesIO(after)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","report.json","preview.png"};raw=z.read("model.glb");b,bb=parse(raw);report=json.loads(z.read("report.json"));assert decode(z.read("preview.png"))[0]>0
 assert len(a["nodes"])==(5 if case=="table" else 4) and len(b["nodes"])==1
 assert a["materials"][0]["pbrMetallicRoughness"]==b["materials"][0]["pbrMetallicRoughness"]
 if "images" in a:
  def image(d,p):
   v=d["bufferViews"][d["images"][0]["bufferView"]];return p[v["byteOffset"]:v["byteOffset"]+v["byteLength"]]
  assert image(a,ab)==image(b,bb) and hashlib.sha256(image(b,bb)).hexdigest()==report["texture_sha256"]
 else:assert "images" not in b and report["texture_sha256"] is None
 count=b["accessors"][0]["count"];area=vol=0;edges=collections.Counter();vs=[]
 for i in range(0,count,3):
  xyz=[struct.unpack_from("<3f",bb,(i+j)*32) for j in range(3)];vs+=xyz;v,w,p=xyz;ab1=[b-a for a,b in zip(v,w)];ac=[b-a for a,b in zip(v,p)];cross=(ab1[1]*ac[2]-ab1[2]*ac[1],ab1[2]*ac[0]-ab1[0]*ac[2],ab1[0]*ac[1]-ab1[1]*ac[0]);area+=math.sqrt(sum(x*x for x in cross))/2
  vol+=(v[0]*(w[1]*p[2]-w[2]*p[1])+v[1]*(w[2]*p[0]-w[0]*p[2])+v[2]*(w[0]*p[1]-w[1]*p[0]))/6
  for x,y in zip(xyz,xyz[1:]+xyz[:1]):edges[x,y]+=1
 assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
 if case=="table":expected=1.2*.6*.04+4*.06*.06*.71;surf=2*(1.2*.6+1.2*.04+.6*.04)+4*2*(.06*.06+2*.06*.71)-8*.06*.06
 else:expected=.6*.4*.1+2*.1*.4*.25+.6*.4*.05;surf=2*(.6*.4+.6*.1+.4*.1)+2*2*(.1*.4+.1*.25+.4*.25)+2*(.6*.4+.6*.05+.4*.05)-8*.1*.4
 assert math.isclose(vol,expected,rel_tol=1e-6) and math.isclose(area,surf,rel_tol=1e-6)
 assert report["source_parts"]==len(a["nodes"]) and report["geometric_watertight"] and report["uv"]=="world_planar" and report["preview"]=="geometry_only"
 assert math.isclose(report["exterior_area_m2"],surf,rel_tol=1e-6)
 return {"volume":vol,"area":area,"triangles":count//3,"artifact_sha256":hashlib.sha256(after).hexdigest()}
