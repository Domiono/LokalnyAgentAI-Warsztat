import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,typed_function_cases067 as m
from typed_function_fixture067 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t=TASK):return self.state.action("chat_send",{"text":t})["answer"]
 def test_actual_both_languages(self):
  for q in (TASK,TASK_GD):
   ans=self.send(q);self.assertIn("4/5 zaliczone",ans);self.assertIn("Niezgodne rekordy: 6",ans)
  self.assertFalse(self.state.w.pending);self.assertEqual({k:(self.root/k).read_bytes() for k in FILES},FILES)
 def test_text_concat_and_polish(self):
  source='def join(a: str, b: str) -> str:\n    return a.upper() + b.strip()\n'
  self.assertEqual(m.results("join.py",source,"a;b;expected\ntekst:żół;tekst: ć ;tekst:ŻÓŁć\n"),["pass"])
 def test_typed_result_mismatch(self):
  source='def test(s):\n    return s == "x"\n'
  self.assertEqual(m.results("test.py",source,"s;expected\ntekst:x;int:1\n"),["fail"])
 def test_integer_len_condition(self):
  source='def test(s: str, limit: int) -> bool:\n    return len(s) >= limit and "a" in s\n'
  self.assertEqual(m.results("test.py",source,"s;limit;expected\ntekst:abc;int:3;bool:true\ntekst:abc;int:4;bool:false\n"),["pass","pass"])
 def test_unknown_type_held(self):
  source='def test(s: str) -> bool:\n    return s.startswith("a")\n'
  self.assertEqual(m.results("test.py",source,"s;expected\nint:2;bool:false\n"),["unknown"])
 def test_arbitrary_code_not_executed(self):
  (self.root/"check.py").write_text('def accepts(name, enabled):\n    return open("sentinel","w")\n')
  self.assertIn(m.BAD,self.send());self.assertFalse((self.root/"sentinel").exists())
 def test_bad_csv(self):
  (self.root/"cases.csv").write_bytes(b"name;enabled;expected\nabc;true;true\n")
  self.assertIn(m.BAD,self.send())
