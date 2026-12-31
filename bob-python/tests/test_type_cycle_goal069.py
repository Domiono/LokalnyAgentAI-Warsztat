import tempfile,unittest,subprocess,sys
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,agent,type_cycle_goal069 as m
from type_cycle_fixture069 import *
class TypeCycle(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self,skip=()):
  for n,b in FILES.items():
   if n not in skip:self.assertEqual((self.root/n).read_bytes(),b,n)
 def proposal(self):
  a=self.send(GOAL);self.assertIn("Potwierdziłem lokalny cykl importów",a);self.assertIn("Zatwierdź zapis",a);self.assertEqual(len(self.state.w.pending),1);self.unchanged();return next(iter(self.state.w.pending))
 def test_actual_read_stale_save_undo(self):
  a=self.send(READ);self.assertIn("Potwierdziłem lokalny cykl importów",a);self.assertFalse(self.state.w.pending)
  k=self.proposal();p=self.root/OTHER;p.write_bytes(FILES[OTHER]+b"\n")
  with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":k})
  self.unchanged([OTHER]);p.write_bytes(FILES[OTHER])
  self.assertIn("Zapisano",self.state.action("apply",{"id":k})["answer"]);self.assertEqual((self.root/TARGET).read_bytes(),EXPECTED);self.unchanged([TARGET])
  self.state.undo.propose(self.state.w);self.state.action("apply",{"id":next(iter(self.state.w.pending))});self.unchanged()
 def test_actual_late_stale_preserves_previous_undo(self):
  notes=self.root/"notes.txt";notes.write_text("before")
  k=self.state.w.propose("notes.txt","after")["proposal"];self.state.action("apply",{"id":k});prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  k=self.proposal();p=self.root/OTHER;original=agent.tempfile.NamedTemporaryFile
  def race(*args,**kwargs):
   temp=original(*args,**kwargs);p.write_bytes(FILES[OTHER]+b"\n");return temp
  with patch.object(agent.tempfile,"NamedTemporaryFile",side_effect=race):
   with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":k})
  self.unchanged([OTHER]);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone(),prior)
 def test_ambiguity_runtime_introspection_and_unsupported(self):
  s={n:b.decode() for n,b in FILES.items()}
  self.assertIsNone(m.select(s,set(FILES)|{"typing.py"}))
  self.assertIsNone(m.select(s,set(FILES)|{"src/cart.py"}))
  self.assertIsNone(m.select(s,set(FILES)-{OTHER}))
  both={**s,**{n:b.decode() for n,b in ALT.items()}};self.assertIsNone(m.select(both,set(both)))
  for bad in [s[TARGET].replace("return cart.name","return Cart()"),s[TARGET].replace("def label","@decorate\ndef label"),s[TARGET].replace("Cart, limit","Other, limit"),s[TARGET].replace("cart.name","get_type_hints(label)"),s[TARGET].replace("cart: Cart","cart: int"),s[TARGET].replace("cart.name","cart.Cart")]:
   self.assertIsNone(m.select({**s,TARGET:bad},set(s)),bad)
  self.assertIsNone(m.select({**s,"unrelated.py":"get_type_hints(label)"},set(s)))
  self.assertFalse(m.request(GOAL+" a potem uruchom projekt"))
  self.assertFalse(m.request("Sprawdź cykliczne importy Python w pliku catalog.py"))
 def test_trusted_runtime_both_entry_orders(self):
  # Only frozen synthetic sources. Never run real workspace modules.
  cases=[(FILES,TARGET,OTHER,EXPECTED,"import catalog,cart; c=cart.Cart(); c.name='parcel'; assert cart.display(c,3)=='parcel'; assert catalog.label.__annotations__['cart']=='Cart' and catalog.label.__annotations__['limit'] is int and catalog.label.__annotations__['return'] is str"),
         (ALT,ALT_TARGET,ALT_OTHER,ALT_EXPECTED,"import measure,shape; c=shape.Shape(); assert shape.result(c,7)==7; assert measure.scaled.__annotations__['shape']=='ShapeRef' and measure.scaled.__annotations__['multiplier'] is int and measure.scaled.__annotations__['return'] is int")]
  for files,path,other,expected,body in cases:
   with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    for n,b in files.items():
     f=root/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
    src=root/path;search=src.parent
    def run(entry):
     payload="import sys; sys.path.insert(0,sys.argv[1]); import "+entry+"; "+body
     return subprocess.run([sys.executable,"-I","-B","-c",payload,str(search)],cwd=root,capture_output=True,timeout=10)
    for entry in [src.stem,Path(other).stem]:
     before=run(entry);self.assertNotEqual(before.returncode,0);self.assertIn(b"partially initialized module",before.stderr)
    selected=m.select({n:b.decode() for n,b in files.items()},set(files));self.assertEqual(selected[2].encode(),expected);src.write_bytes(expected)
    for entry in [src.stem,Path(other).stem]:
     r=run(entry);self.assertEqual(r.returncode,0,r.stderr)
    print("actual trusted fixture",path,"both entry orders ImportError -> both PASS; runtime behavior and unrelated annotation types preserved")
    self.assertEqual((root/other).read_bytes(),files[other])
 def test_actual_alt_alias_existing_annotations(self):
  for n in FILES:(self.root/n).unlink()
  for n,b in ALT.items():
   f=self.root/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
  a=self.send(GOAL);self.assertIn("Zatwierdź zapis",a);k=next(iter(self.state.w.pending));row=self.state.w.pending[k];self.assertEqual(row["path"],ALT_TARGET);self.assertEqual(row["text"].encode(),ALT_EXPECTED)
  self.state.action("apply",{"id":k});self.assertEqual((self.root/ALT_TARGET).read_bytes(),ALT_EXPECTED)
