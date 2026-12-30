import tempfile,unittest
from pathlib import Path
from asset_usage061 import request,run,BAD
from usage_fixture061 import FILES
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
Q="Gdzie używany jest zasób textures/a.png?"
class TestUsage(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(request(Q),"textures/a.png");self.assertEqual(request("Znajdź odwołania do zasobu res://textures/a.png"),"textures/a.png")
  self.assertEqual(request("Gdzie używany jest plik ../a.png"),"");self.assertEqual(request("Gdzie używany jest plik secret/a.png"),"")
  self.assertIsNone(request("Usuń zasób textures/a.png"))
 def test_actual_route(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():p=d/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
   s=State(Workspace(td),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close)
   answer=s.chat.send(Q)["answer"];self.assertIn("Jawne odwołania do res://textures/a.png: 3.",answer)
   for x in ("controller.gd:2","scene.tscn:3","material.tres:3 (ma UID)","Brak wyniku nie oznacza"):self.assertIn(x,answer)
   for x in ("controller.gd:3","controller.gd:4","scene.tscn:4","secret/"):self.assertNotIn(x,answer)
   self.assertEqual(s.chat.send("Gdzie używany jest plik ../a.png")["answer"],BAD)
   self.assertEqual({k:(d/k).read_bytes() for k in FILES},FILES)
if __name__=="__main__":unittest.main()
