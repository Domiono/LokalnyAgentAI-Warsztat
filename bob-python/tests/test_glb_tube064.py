import unittest,tempfile,base64
import glb_tube064 as a
from glb_tube_fixture064 import Q,BAD,verify
from agent import Workspace,Memory
import gui
class NoModel:
 def complete(self,*args):raise AssertionError
class Tube(unittest.TestCase):
 def test_geometry(self):verify(a.build(a.request(Q))[0])
 def test_hold(self):
  for q in (BAD,"Zbuduj rure po trasie: 0/0; 40/40 cm promien 5 cm scianka 1 cm","Zbuduj rure po trasie: 0/0; 100/0; 0/0 cm promien 5 cm scianka 1 cm","Zbuduj rure po trasie: 0/0; 100/0 cm promien 5 cm scianka 5 cm"):
   with self.assertRaises(ValueError):a.build(a.request(q))
 def test_straight_and_reverse(self):
  for p in ([(0,0),(0,10000)],[(0,0),(-10000,0),(-10000,-8000)]):
   b,_,r=a.build((p,500,100));self.assertEqual(r["triangles"],64*len(p))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    r=s.action("chat_send",{"text":Q});verify(base64.b64decode(r["model_archive"]))
    hold=s.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem rury",hold["answer"]);self.assertFalse(hold.get("model_archive"))
   finally:mem.db.close()
