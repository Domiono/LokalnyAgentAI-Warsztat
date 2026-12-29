import json,struct,tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui
class NoModel:
 def complete(self,*a):raise AssertionError
def fixture():
 d={"asset":{"version":"2.0"},"accessors":[{"count":24},{"count":36}],"meshes":[{"primitives":[{"attributes":{"POSITION":0},"indices":1}]}],"materials":[{}],"textures":[{}],"skins":[{}],"animations":[{},{}],"images":[{"uri":"https://example.invalid/private-token"}]}
 x=json.dumps(d).encode();x+=b' '*(-len(x)%4)
 return struct.pack("<4sII",b'glTF',2,len(x)+20)+struct.pack("<I4s",len(x),b'JSON')+x
class Summary(unittest.TestCase):
 def test_named_static_model(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);files={"mesh.glb":fixture(),"bad.glb":b"wrong"}
   for k,v in files.items():(root/k).write_bytes(v)
   m=Memory(":memory:");s=gui.State(Workspace(root),m,NoModel())
   r=s.action("chat_send",{"text":"Sprawdź model 3D GLB w pliku mesh.glb"})["answer"]
   for expected in ("siatki: 1","prymitywy: 1","wierzchołków: 24","trójkąty: 12","Materiały: 1","tekstury: 1","skiny: 1","animacje: 2","ograniczony spis): 1","Nie pobrałem URI"):self.assertIn(expected,r)
   self.assertNotIn("private-token",r)
   self.assertIn("Nie potwierdziłem metadanych",s.action("chat_send",{"text":"Sprawdź model GLB w pliku bad.glb"})["answer"])
   self.assertEqual({k:(root/k).read_bytes() for k in files},files);m.db.close()
if __name__=="__main__":unittest.main()
