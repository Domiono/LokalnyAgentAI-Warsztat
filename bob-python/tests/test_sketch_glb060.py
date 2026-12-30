import json,struct,math,tempfile,unittest,base64
from pathlib import Path
from creative_recipe import validate_recipe
from sketch_glb060 import build,CAP
from glb_scene060 import inspect
from sketch_surface060 import modify
from sketch_parts060 import build as parts,request
from test_sketch_parts060 import START,ADD,TOP
from test_photo_reopen054 import NoModel
from gui import State
from agent import Workspace,Memory

def parse(raw):
    magic,v,n=struct.unpack_from("<4sII",raw);assert magic==b"glTF" and v==2 and n==len(raw)
    length,kind=struct.unpack_from("<I4s",raw,12);assert kind==b"JSON"
    doc=json.loads(raw[20:20+length]);size,b=struct.unpack_from("<I4s",raw,20+length);assert b==b"BIN\0" and size==len(raw)-28-length
    return doc,raw[28+length:]

def verify(raw):
    doc,bin=parse(raw)
    assert len(raw)<=CAP and all("uri" not in o for o in doc["buffers"]+doc.get("images",[]))
    for mesh in doc["meshes"]:
        p=mesh["primitives"][0];a=doc["accessors"][p["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]]
        records=list(struct.iter_unpack("<8f",bin[v["byteOffset"]:v["byteOffset"]+v["byteLength"]]))
        assert len(records)==a["count"] and len(records)%3==0
        for i in range(0,len(records),3):
            x,y,z=records[i:i+3];u=[y[j]-x[j] for j in range(3)];w=[z[j]-x[j] for j in range(3)];n=x[3:6]
            cross=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]
            assert sum(a*b for a,b in zip(cross,n))>0
            assert abs(sum(v*v for v in n)-1)<1e-5
            assert all(math.isfinite(f) for record in (x,y,z) for f in record)
        for j in range(3):assert a["min"][j]==min(t[j] for t in records) and a["max"][j]==max(t[j] for t in records)
    for image in doc.get("images",[]):
        v=doc["bufferViews"][image["bufferView"]];png=bin[v["byteOffset"]:v["byteOffset"]+v["byteLength"]]
        assert png[:8]==b"\x89PNG\r\n\x1a\n" and png[-8:-4]==b"IEND"
    return doc,inspect(lambda off,n:raw[off:off+n],len(raw))

class TestGlb(unittest.TestCase):
    def recipe(self):
        a=parts(request(START));a=parts(request(ADD),a);a=parts(request(TOP),a)
        return modify(a,"podstawa","material","wood")
    def test_content(self):
        a=self.recipe();raw=build(a);doc,bounds=verify(raw)
        self.assertEqual(len(doc["meshes"]),3);self.assertEqual(len(doc["materials"]),2);self.assertEqual(len(doc["images"]),1)
        self.assertEqual(doc["nodes"][2]["name"],"uchwyt")
        self.assertEqual(doc["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"],[.35,.35,.35,1])
        self.assertEqual(build(a),raw)
        self.assertIn("0.180 × 0.300 × 0.180 m",bounds)
    def test_all_shapes(self):
        a=self.recipe()
        a["parts"]=[{"name":"p"+str(i),"shape":s,"position":[i*.3,.1,.4],"size":[.25,.18,.3],"rotation":[15,20,45],"material":"bazowy","bevel":.01 if s in ("box","cylinder") else 0} for i,s in enumerate(("box","cylinder","sphere","cone","torus"))]
        a["materials"]=a["materials"][:1]
        d,_=verify(build(a));self.assertEqual(len(d["meshes"]),5)
    def test_route(self):
        with tempfile.TemporaryDirectory() as t:
            s=State(Workspace(Path(t)),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close);s.creative.root=Path(t)/"jobs"
            for cmd in (START,ADD,TOP):s.chat.send(cmd)
            job=s.chat.history()[-1]["local_blender"]["job_id"]
            r=s.action("chat_sketch_glb",{"job_id":job});self.assertEqual(r["name"],"Bob-szkic.glb");verify(base64.b64decode(r["data"]))
            with self.assertRaises(ValueError):s.action("chat_sketch_glb",{"job_id":"fake"})
