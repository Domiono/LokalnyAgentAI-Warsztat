import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,pasted_trace065 as m
from pasted_trace_fixture065 import *
class NoModel:
 def complete(self,*args):raise AssertionError
class PastedTrace(unittest.TestCase):
 def fixture(self,go,extra=None):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for k,v in {**FILES,**(extra or {})}.items():
    p=root/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
   w=Workspace(root);mem=Memory(":memory:");s=gui.State(w,mem,NoModel())
   try:go(root,w,s,mem)
   finally:mem.db.close()
 def test_full_private_real_chat(self):
  def go(root,w,s,mem):
   import public_web,web_search
   with patch.object(public_web,"read_url",side_effect=AssertionError),patch.object(web_search,"search",side_effect=AssertionError):
    answer=s.action("chat_send",{"text":Q})["answer"]
   self.assertIn(EXPECTED,answer);self.assertIn("Ostatnia ramka zgodna: calc.py:2",answer)
   self.assertNotIn("opaque-customer",answer);self.assertNotIn("/private_example",answer)
   stored=" ".join(x[0] for x in mem.db.execute("SELECT content FROM chat_messages"))
   self.assertNotIn("opaque-customer",stored);self.assertNotIn("/private_example",stored);self.assertIn(m.LABEL,stored)
   self.assertFalse(w.pending);self.assertEqual({k:(root/k).read_bytes() for k in FILES},FILES)
   (root/"calc.py").write_bytes(b"def calc(x):\n    return x/2\n")
   answer=s.action("chat_send",{"text":Q})["answer"]
   self.assertIn(STALE_EXPECTED,answer);self.assertIn("Ostatnia ramka nie jest potwierdzona",answer)
  self.fixture(go)
 def test_ambiguous_and_unknown_suffix(self):
  def go(root,w,s,mem):
   answer=s.action("chat_send",{"text":Q.replace("/private_example/calc.py","/private_example/sub/calc.py")})["answer"]
   self.assertIn("Ostatnia ramka nie jest potwierdzona",answer)
  self.fixture(go,{"sub/calc.py":FILES["calc.py"]})
 def test_chained_and_unsupported_held(self):
  def go(root,w,s,mem):
   for q in (Q+"\n"+Q,Q.replace("ZeroDivisionError","CustomError"),Q.replace("    return x/0","")):
    self.assertIn(m.BAD,s.action("chat_send",{"text":q})["answer"])
  self.fixture(go)
 def test_snapshot_race(self):
  def go(root,w,s,mem):
   actual=m.inspect
   def race(*a,**kw):
    r=actual(*a,**kw);(root/"calc.py").write_bytes(b"x=1");return r
   with patch.object(m,"inspect",side_effect=race):self.assertIn(m.STALE,s.action("chat_send",{"text":Q})["answer"])
  self.fixture(go)
