import unittest,tempfile
from pathlib import Path
import gui,textdiff053 as t
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class TestDiff(unittest.TestCase):
 def test_line_diff_and_secret(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);a=root/"a.py";b=root/"b.py"
   av=b"x=1\napi_key = 'synthetic_a'\ny=2\n";bv=b"x=1\napi_key = 'synthetic_b'\nnew=3\ny=2\n";a.write_bytes(av);b.write_bytes(bv)
   m=Memory(":memory:");s=gui.State(Workspace(root),m,NoModel())
   r=s.action("chat_send",{"text":"Pokaż różnice tekstowe plików a.py i b.py"})["answer"]
   self.assertIn("usunięte z A 1; dodane w B 2; wspólne wiersze 2",r);self.assertIn("+ B:3: new=3",r);self.assertIn("- A:2: [ukryto",r);self.assertNotIn("synthetic_",r);self.assertEqual(a.read_bytes(),av);self.assertEqual(b.read_bytes(),bv)
   m.db.close()
 def test_bounds_and_same(self):
  self.assertIn("400 wierszy",t.report("x\n"*401,""))
  self.assertIn("usunięte z A 0; dodane w B 0; wspólne wiersze 1",t.report("x\r\n","x\n"))
  self.assertIn("pierwszych 20",t.report("a\n"*30,"b\n"*30))
  self.assertIn("prywatny klucz",t.report("-----BEGIN PRIVATE KEY-----",""))
if __name__=="__main__":unittest.main()
