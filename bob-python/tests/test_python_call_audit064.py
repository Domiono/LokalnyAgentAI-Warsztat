import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import python_call_audit064 as a
from python_call_audit_fixture064 import FILES,Q,DETAILS
from agent import Workspace,Memory
import gui
class NoModel:
 def complete(self,*args):raise AssertionError("Unexpected inference")
class TestCallAudit(unittest.TestCase):
 def test_exact_candidates(self):
  out=a.analyze(FILES["Billing.py"].decode())
  self.assertIn(Q[0][1],out)
  for v in DETAILS:self.assertIn(v,out)
  self.assertNotIn("wiersz 11,",out)
 def test_quoted_and_optional(self):
  out=a.analyze("def foo(a=1,b=2):\n    pass\nfoo([1,2],b='x,y') # false comma\nfoo()\n")
  self.assertIn("sprawdzone wywołania 2; kandydaci na błędy 0",out)
 def test_nested_or_unsupported(self):
  for src in ("def foo(a):\n    pass\nfoo(*items)","@deco\ndef foo(a):\n    pass\nfoo()","def foo(a):\n    pass\nfoo(a=lambda x: x)","def foo(*args):\n    pass\nfoo()"):
   self.assertIn("Zakres niepełny",a.analyze(src));self.assertIn("kandydaci na błędy 0",a.analyze(src))
  self.assertIn("Kontrola argumentów niepełna",a.analyze(FILES["Complex.py"].decode()))
 def test_dispatch_read_only(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for n,b in FILES.items():(d/n).write_bytes(b)
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   import web_search
   with patch.object(web_search,"search",side_effect=AssertionError("unexpected network")):
    ans=s.action("chat_send",{"text":Q[0][0]})["answer"]
   for v in DETAILS:self.assertIn(v,ans)
   self.assertEqual({n:(d/n).read_bytes() for n in FILES},FILES)
   mem.db.close()
