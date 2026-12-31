import unittest,tempfile,base64
from agent import Workspace,Memory
import gui,glb_hollow_outline067 as g
from hollow_outline_fixture067 import Q,Q2,BAD,BAD2,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Hollow(unittest.TestCase):
 def test_geometry(self):
  for i,q in enumerate((Q,Q2),1):
   cmd=g.request(q);verify(g.build(cmd)[0],i)
   a,b,h=cmd;verify(g.build((list(reversed(a)),list(reversed(b)),h))[0],i)
   with self.assertRaises(ValueError):g.build((a,list(reversed(b)),h))
  for q in (BAD,BAD2):
   with self.assertRaises(ValueError):g.build(g.request(q))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    for i,q in enumerate((Q,Q2),1):
     res=s.action("chat_send",{"text":q});self.assertIn("Wytłoczyłem własną bryłę z otworem",res["answer"]);verify(base64.b64decode(res["model_archive"]),i)
    for q in (BAD,BAD2):
     res=s.action("chat_send",{"text":q});self.assertIn("Nie utworzyłem bryły z otworem",res["answer"]);self.assertNotIn("model_archive",res)
   finally:mem.db.close()
