import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_polygon063 as polygon
from glb_polygon_fixture063 import Q,BAD,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Polygon(unittest.TestCase):
 def test_shape(self):
  raw,p,r=polygon.build(polygon.request(Q));verify(raw)
  points,height=polygon.request(Q);verify(polygon.build((list(reversed(points)),height))[0])
  for q in (BAD,"Wytlocz obrys: 0/0; 10/0; 20/0 cm wysokosc 20 cm","Wytlocz obrys: 0/0; 0/0; 0/20 cm wysokosc 20 cm"):
   with self.assertRaises(ValueError):polygon.build(polygon.request(q))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn("20 trójkątów",res["answer"])
    self.assertTrue(res.get("model_archive"));verify(base64.b64decode(res["model_archive"]))
    bad=s.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem",bad["answer"]);self.assertFalse(bad.get("model_archive"))
   finally:m.db.close()
