import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui
import project_decisions064 as a
from project_decisions_fixture064 import FILES,CHANGED,Q
class NoModel:
 def complete(self,*args):raise AssertionError("Unexpected inference")
class Decisions(unittest.TestCase):
 def test_scope_and_change(self):
  data=dict(FILES);read=data.__getitem__;key="a"*64;other="b"*64
  raw,msg=a.apply("{}",key,a.request(Q[0][0]),read);self.assertIn(Q[0][1],msg)
  self.assertIn(Q[1][1],a.apply(raw,key,a.request(Q[1][0]),read)[1])
  self.assertNotIn("Utrzymaj",a.apply(raw,other,a.request(Q[1][0]),read)[1])
  data["Logic.py"]=CHANGED;self.assertIn(Q[2][1],a.apply(raw,key,a.request(Q[2][0]),read)[1])
  del data["Logic.py"];self.assertIn("niezweryfikowany",a.apply(raw,key,a.request(Q[1][0]),lambda p:data.get(p,b"\xff"))[1])
  raw,msg=a.apply(raw,key,a.request(Q[3][0]),read);self.assertIn(Q[3][1],msg);self.assertIn(Q[4][1],a.apply(raw,key,a.request(Q[4][0]),read)[1])
 def test_hold(self):
  for cmd in (("save","Logic.py","token: abc"),("save","../Logic.py","tekst"),("save","Logic.py","mail a@b.invalid")):
   self.assertIsNone(a.apply("{}", "a"*64,cmd,lambda p:FILES["Logic.py"])[0])
  self.assertIsNone(a.apply("{}", "a"*64,a.request(Q[0][0]),lambda p:b"password = 'example'")[0])
  self.assertIsNone(a.apply('{"a":{},"a":{}}', "a"*64,a.request(Q[0][0]),lambda p:FILES[p])[0])
 def test_replace(self):
  raw,_=a.apply("{}", "a"*64,a.request(Q[0][0]),lambda p:FILES[p]);raw,_=a.apply(raw,"a"*64,("save","Logic.py","Nowa decyzja"),lambda p:CHANGED)
  msg=a.apply(raw,"a"*64,a.request(Q[1][0]),lambda p:CHANGED)[1];self.assertIn("Nowa decyzja",msg);self.assertNotIn("Utrzymaj",msg)
 def test_actual_restart(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for n,b in FILES.items():(d/n).write_bytes(b)
   def call(i):
    mem=Memory(d/'m.sqlite');s=gui.State(Workspace(td),mem,NoModel())
    try:
     with patch("web_search.search",side_effect=AssertionError("unexpected network")):
      return s.action("chat_send",{"text":Q[i][0]})["answer"]
    finally:mem.db.close()
   self.assertIn(Q[0][1],call(0));self.assertIn(Q[1][1],call(1))
   (d/"Logic.py").write_bytes(CHANGED);self.assertIn(Q[2][1],call(2));self.assertIn(Q[3][1],call(3));self.assertIn(Q[4][1],call(4));self.assertEqual((d/"Logic.py").read_bytes(),CHANGED)
