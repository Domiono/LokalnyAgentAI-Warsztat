"""Independent actual static GLB fit: all world triangles and exact binary."""
import copy,io,json,struct,zipfile,hashlib
from glb_pbr_bind_fixture065 import parse
from glb_relative_place_fixture066 import FILES as layout
from glb_mirror_fixture067 import FILES as asymmetric
from glb_scene060 import inspect
Q1="Dopasuj cały model GLB layout.glb do wymiarów szerokość 180 cm, wysokość 90 cm, głębokość 70 cm bez zachowania proporcji i postaw na podłożu"
Q2="Dopasuj model GLB asym.glb do wymiarów 90x125x60 cm (X/Y/Z), bez zachowania proporcji"
Q3="Przeskaluj model GLB nonindex.glb do wymiarów 75x40x130 cm (X/Y/Z), bez zachowania proporcji i ustaw na ziemi"
def pack(doc,b):
 js=json.dumps(doc,separators=(",",":")).encode();js+=b" "*((-len(js))%4)
 return struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(b),len(js),b"JSON")+js+struct.pack("<I4s",len(b),b"BIN\0")+b
def files():
 raw=layout["layout.glb"];doc,b=parse(raw)
 f={"layout.glb":raw,"asym.glb":asymmetric["asym.glb"],"nonindex.glb":asymmetric["nonindex.glb"]}
 for kind in ("animation","singular","orphan"):
  d=copy.deepcopy(doc)
  if kind=="animation":d["animations"]=[]
  elif kind=="singular":d["nodes"][5]["scale"]=[0,1.5,.5]
  else:d["nodes"].append({"name":"orphan","mesh":0})
  f[kind+".glb"]=pack(d,b)
 return f
FILES=files()
CASES=[(Q1,"layout.glb",(1.8,.9,.7),True),(Q2,"asym.glb",(.9,1.25,.6),False),(Q3,"nonindex.glb",(.75,.4,1.3),True)]
HOLDS=[Q1.replace("layout.glb",f) for f in ("animation.glb","singular.glb","orphan.glb","missing.glb")]+[Q1.replace("180 cm","10001 cm"),Q1.replace("180 cm","0 cm"),Q2.replace(", bez zachowania proporcji",""),Q2.replace(" (X/Y/Z)","")]
def verify(blob,case):
 _,name,targets,ground=case;src=FILES[name];old,b=parse(src)
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"};raw=z.read("model.glb");doc,new=parse(raw);r=json.loads(z.read("report.json"));assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
 assert b==new;wrapper=doc["nodes"].pop();assert wrapper["children"]==old["scenes"][0]["nodes"]
 doc["scenes"][0]["nodes"]=wrapper["children"];assert doc==old
 a=[];c=[];inspect(lambda i,n:src[i:i+n],len(src),triangles=a);inspect(lambda i,n:raw[i:i+n],len(raw),triangles=c)
 def bounds(ts):return [[min(p[k] for t in ts for p in t) for k in range(3)],[max(p[k] for t in ts for p in t) for k in range(3)]]
 bounds0=bounds(a);center=[sum(row[k] for row in bounds0)/2 for k in range(3)];scale=[t/(bounds0[1][k]-bounds0[0][k]) for k,t in enumerate(targets)]
 def transform(p):return [(p[k]-center[k])*scale[k]+center[k] for k in range(3)]
 expected=[[transform(p) for p in t] for t in a];floor=bounds(expected)[0][1] if ground else 0
 for t in expected:
  for p in t:p[1]-=floor
 assert len(a)==len(c)==r["triangles"] and len(old["nodes"])==r["nodes_preserved"]
 assert all(abs(x-y)<1e-6 for t,w in zip(expected,c) for p,q in zip(t,w) for x,y in zip(p,q))
 assert (not ground or abs(bounds(c)[0][1])<1e-7) and r["grounded_y0"]==ground
 assert all(abs((bounds(c)[1][k]-bounds(c)[0][k])-t)<1e-6 for k,t in enumerate(targets))
 assert r["source_sha256"]==hashlib.sha256(src).hexdigest() and r["output_sha256"]==hashlib.sha256(raw).hexdigest() and r["bin_sha256"]==hashlib.sha256(b).hexdigest()
 return r
