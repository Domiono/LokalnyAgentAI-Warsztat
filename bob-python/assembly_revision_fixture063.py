import io,json,zipfile,math
from glb_assembly_fixture063 import FILES,Q,verify as verify_base,split
REV="Przesun druga czesc o 100/50/-100 cm"
REV2="Ustaw druga czesc na 150/0/100 cm"
def read(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None
  doc,bin=split(z.read("model.glb"));r=json.loads(z.read("report.json"))
  return doc,bin,r
def verify(a,b,c):
 verify_base(a)
 da,ba,ra=read(a);db,bb,rb=read(b);dc,bc,rc=read(c)
 assert ba==bb==bc
 assert rb["translation_second_m"]==[3,.5,0] and rc["translation_second_m"]==[1.5,0,1]
 assert rb["triangles"]==rc["triangles"]==ra["triangles"]==8
 assert db["nodes"][3]["translation"]==[3,.5,0] and dc["nodes"][3]["translation"]==[1.5,0,1]
 assert all(math.isclose(x,y,abs_tol=1e-6) for x,y in zip(rb["dimensions_m"],[4.65,2.0,0]))
 assert all(math.isclose(x,y,abs_tol=1e-6) for x,y in zip(rc["dimensions_m"],[3.15,1.5,1.0]))
 db["nodes"][3]["translation"]=da["nodes"][3]["translation"];dc["nodes"][3]["translation"]=da["nodes"][3]["translation"]
 assert da==db==dc
