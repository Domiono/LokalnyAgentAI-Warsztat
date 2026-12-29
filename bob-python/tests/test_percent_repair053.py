import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,bounded_repair052 as b
class NoModel:
 def complete(self,*a):raise AssertionError
class Percent(unittest.TestCase):
 def test_named_file_and_approval(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/"price.py";raw=b"def discounted_price(price, discount):\n    return price * (1 - discount)\n";p.write_bytes(raw)
   m=Memory(":memory:");s=gui.State(Workspace(root),m,NoModel())
   r=s.action("chat_send",{"text":"Popraw rabat w pliku price.py żeby 20 oznaczało 20%"})
   self.assertIn("konwencję wejścia",r["answer"]);self.assertEqual(p.read_bytes(),raw);self.assertEqual(len(r["proposals"]),1)
   s.action("apply",{"id":r["proposals"][0]["id"]})
   expected=raw.replace(b"1 - discount",b"1.0 - discount / 100.0");self.assertEqual(p.read_bytes(),expected)
   # Execute only a synthetic authored test function, never arbitrary project source.
   env={};exec(expected,env)
   for price in range(0,51,2):
    for percent in range(0,101,5):
     self.assertAlmostEqual(env["discounted_price"](price,percent),price*(100-percent)/100)
   r=s.action("chat_send",{"text":"Popraw rabat w pliku price.py żeby 20 oznaczało 20%"});self.assertIn("Nie potwierdziłem",r["answer"]);self.assertEqual(p.read_bytes(),expected)
   m.db.close()
 def test_unknown_held_and_godot_exact(self):
  for src in ["def discounted_price(price, discount) -> int:\n return price * (1-discount)\n","def total(price, discount):\n return price * (1-discount)\n","def discounted_price(price, discount):\n return price * (1-discount/100)\n"]:
   self.assertIsNone(b.candidate("percent",src,False))
  p="extends RefCounted\nfunc discounted_price(price: float, discount: float) -> float:\n\treturn price * (1 - discount)\n"
  self.assertEqual(b.candidate("percent",p,True),(2,"return price * (1.0 - discount / 100.0)"))
if __name__=="__main__":unittest.main()
