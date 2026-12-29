import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Agent,Workspace,Memory
class Model:
 def __init__(self,f,values):self.f=f;self.values=iter(values)
 def edit_file(self,path,original,task,lessons,error):
  value=next(self.values)
  return value() if callable(value) else value
class DirectGuard(unittest.TestCase):
 def test_source_mutation_during_inference_refuses_stale_patch(self):
  with tempfile.TemporaryDirectory() as td:
   f=Path(td)/"calc.py";f.write_text("def add(a,b):\n    return a-b\n")
   def external():f.write_text("def add(a,b):\n    return a*b\n");return "def add(a,b):\n    return a+b\n"
   m=Memory(":memory:");w=Workspace(td);a=Agent(w,m,Model(f,[external,"def add(a,b):\n    return a+b\n"]))
   with patch("agent.preview_mode",return_value=False):r=a.run("Popraw calc.py")
   self.assertIn("Plik zmienił się od odczytu",r);self.assertFalse(w.pending);self.assertIn("a*b",f.read_text());m.db.close()
 def test_bad_float_guard_retry_and_generic_snapshot(self):
  with tempfile.TemporaryDirectory() as td:
   f=Path(td)/"clock.gd";source="extends RefCounted\nfunc step_clock(hour: float, delta: float) -> float:\n    return hour + delta\n";f.write_text(source)
   bad=source.replace("hour + delta","(hour + delta) % 24");good=source.replace("hour + delta","fposmod(hour + delta, 24.0)")
   m=Memory(":memory:");w=Workspace(td);a=Agent(w,m,Model(f,[bad,good]))
   with patch("agent.preview_mode",return_value=False):r=a.run("Popraw clock.gd")
   self.assertIn("Przygotowano",r);self.assertEqual(next(iter(w.pending.values()))["text"],good);self.assertEqual(f.read_text(),source)
   w.pending.clear();a.call("read_file",{"path":"clock.gd"});f.write_text(source+"# external\n")
   with self.assertRaisesRegex(ValueError,"zmienił się od odczytu"):a.call("propose_file",{"path":"clock.gd","text":good})
   self.assertFalse(w.pending);m.db.close()
