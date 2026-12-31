import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,helper_composition066 as c
from helper_composition_fixture066 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():
   f=self.root/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_actual_caller_and_helper_cases(self):
  self.assertIn("Zaliczone 0/4",self.send(SAVE));self.assertIn("Zaliczone 0/3",self.send(SAVE_HELPER))
  answer=self.send(TASK);self.assertIn("Wywołanie Invoice.py: przed 0/4, po propozycji 4/4",answer)
  self.assertIn("Próby samego pliku pomocniczego po zmianie 3/3",answer)
  p=next(iter(self.state.w.pending));self.assertEqual(self.state.w.pending[p]["path"],"billing/price.py")
  self.assertEqual((self.root/"billing/price.py").read_bytes(),FILES["billing/price.py"])
  self.state.action("apply",{"id":p})
  self.assertEqual((self.root/"billing/price.py").read_bytes(),EXPECTED)
  self.assertEqual((self.root/"Invoice.py").read_bytes(),FILES["Invoice.py"])
  self.assertEqual((self.root/"billing/unrelated.py").read_bytes(),FILES["billing/unrelated.py"])
 def test_other_caller_regression_held(self):
  self.send(SAVE);self.assertIn("Zaliczone 3/3",self.send(SAVE_OTHER))
  self.assertIn(c.HOLD,self.send(TASK));self.assertFalse(self.state.w.pending)
 def test_stale_caller_holds_approval(self):
  self.send(SAVE);self.send(TASK);p=next(iter(self.state.w.pending))
  (self.root/"Invoice.py").write_bytes(FILES["Invoice.py"]+b"# changed\n")
  with self.assertRaisesRegex(ValueError,"wywołania"):self.state.action("apply",{"id":p})
  self.assertEqual((self.root/"billing/price.py").read_bytes(),FILES["billing/price.py"])
 def test_scope_and_no_execution(self):
  self.assertIn(c.BAD,self.send(SAVE.replace("Invoice.py","billing/price.py")))
  f=self.root/"billing/price.py";f.write_text("def charge(price,qty):\n print(price)\n return price+qty")
  self.assertIn(c.BAD,self.send(SAVE))
 def test_no_helper_cases_transparent(self):
  self.send(SAVE);self.assertIn("Brak osobnych zapisanych prób",self.send(TASK))
 def test_argument_expression_rejected(self):
  p=self.root/"Invoice.py";p.write_bytes(FILES["Invoice.py"].replace(b"fee(price,qty)",b"fee(price/qty,qty)"))
  self.assertIn(c.BAD,self.send(SAVE))
 def test_ambiguous_two_helpers_held(self):
  (self.root/"Invoice.py").write_text("from one import amount\nfrom two import margin\ndef checkout_price(x,y):\n return amount(x,y)+margin(x,y)\n")
  for name in ("one","two"):(self.root/(name+".py")).write_text(f"def {'amount' if name=='one' else 'margin'}(x,y):\n return x+y\n")
  self.send("Zapisz testy wywolan w Invoice.py dla 2 i 3 wynik 11 oraz 4 i 5 wynik 29 oraz 0 i 4 wynik 4 oraz 3 i 7 wynik 31")
  self.assertIn(c.HOLD,self.send(TASK));self.assertFalse(self.state.w.pending)
 def test_unsupported_relevant_scope_holds(self):
  self.send(SAVE)
  (self.root/"billing/price.py").write_text("def charge(price,qty):\n print(price)\n return price+qty")
  self.assertIn(c.HOLD,self.send(TASK));self.assertFalse(self.state.w.pending)
 def test_changed_caller_memory_holds_approval(self):
  self.send(SAVE);self.send(TASK);pid=next(iter(self.state.w.pending))
  self.send("Usun testy wywolan w Invoice.py")
  with self.assertRaisesRegex(ValueError,"wywołania"):self.state.action("apply",{"id":pid})
 def test_dynamic_package_rejected(self):
  (self.root/"billing/__init__.py").write_text("__path__.append('elsewhere')")
  self.assertIn(c.BAD,self.send(SAVE))
 def fixture_add(self,files):
  for k,v in files.items():
   f=self.root/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
 def test_heldout_render_composition(self):
  self.fixture_add({"Render.py":b"from core.pixel import pixel_count as pixels\ndef render(width,height):\n return pixels(width,height)*2+1\n","core/__init__.py":b"","core/pixel.py":b"def pixel_count(width,height):\n return width + height\n"})
  answer=self.send("Zapisz testy wywolan w Render.py dla 4 i 2 wynik 17 oraz 10 i 3 wynik 61 oraz 0 i 5 wynik 1 oraz 6 i 7 wynik 85")
  self.assertIn("Zaliczone 0/4",answer)
  self.assertIn("po propozycji 4/4",self.send("Gra zle wyswietla obraz, popraw to"))
  row=next(iter(self.state.w.pending.values()));self.assertEqual(row["path"],"core/pixel.py");self.assertIn("width * height",row["text"])
 def test_heldout_precedence_composition(self):
  self.fixture_add({"Report.py":b"from stats.mean import average\ndef srednia(x,y):\n return average(x,y)*3+5\n","stats/__init__.py":b"","stats/mean.py":b"def average(a,b):\n return a + b / 2\n"})
  answer=self.send("Zapisz testy wywolan w Report.py dla 8 i 2 wynik 20 oraz 10 i 0 wynik 20 oraz -8 i 2 wynik -4 oraz 1.5 i 2.5 wynik 11")
  self.assertIn("Zaliczone 0/4",answer)
  self.assertIn("po propozycji 4/4",self.send("Srednia zle liczy, popraw to"))
  row=next(iter(self.state.w.pending.values()));self.assertEqual(row["path"],"stats/mean.py");self.assertIn("(a + b) / 2",row["text"])
 def test_helper_independent_cases_conflict_hold(self):
  self.send(SAVE)
  self.assertIn("Zaliczone 3/3",self.send("Zapisz testy w billing/price.py dla 10 i 2 wynik 12 oraz 20 i 3 wynik 23 oraz 0 i 5 wynik 5"))
  self.assertIn(c.HOLD,self.send(TASK));self.assertFalse(self.state.w.pending)
 def test_not_a_test_command(self):
  self.assertIsNone(c.request("Co oznaczają testy wywołań?"))
  self.assertIsNone(c.request("Napisz artykuł o testy wywolan w Python"))
