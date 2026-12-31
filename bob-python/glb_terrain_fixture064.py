import io,json,struct,zipfile,math,hashlib
from material_jobs import png_bytes
VALUES=[0,64,128,255,32,96,160,224,255,128,64,0]
FILES={"Height.png":png_bytes(4,3,bytes(VALUES),1),"Color.png":png_bytes(2,2,bytes([255,0,0]*4),3)}
Q="Zbuduj teren z mapy wysokosci Height.png szerokosc 20 m glebokosc 10 m wysokosc 3 m"
BAD=Q.replace("Height.png","Color.png")
def verify(raw):
 from glb_scene060 import inspect
 from png_alpha056 import decode
 from glb_preview060 import cross,sub,norm
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  g=z.read("model.glb");r=json.loads(z.read("report.json"));p=z.read("preview.png")
 assert r["grid"]==[4,3] and r["triangles"]==12 and r["open_surface"] and r["source_sha256"]==hashlib.sha256(FILES["Height.png"]).hexdigest()
 assert r["height_min_m"]==0 and r["height_max_m"]==3
 m={};tri=[];inspect(lambda i,n:g[i:i+n],len(g),triangles=tri,metrics=m)
 assert m["triangles"]==12 and m["dims"]==[20,3,10]
 actual={tuple(round(x,5) for x in p) for t in tri for p in t}
 expected={tuple(round(v,5) for v in (20*(x/3-.5),3*VALUES[y*4+x]/255,10*(y/2-.5))) for y in range(3) for x in range(4)}
 assert actual==expected,(actual,expected)
 n=struct.unpack_from("<I",g,12)[0];doc=json.loads(g[20:20+n]);bin=g[28+n:];assert len(bin)==12*3*32
 rows=list(struct.iter_unpack("<8f",bin));assert all(v[4]>0 and abs(math.sqrt(sum(q*q for q in v[3:6]))-1)<1e-6 for v in rows)
 for v in rows:assert abs(v[6]-(v[0]/20+.5))<1e-6 and abs(v[7]-(v[2]/10+.5))<1e-6
 assert decode(p)[:2]==(256,256);return m["dims"]
