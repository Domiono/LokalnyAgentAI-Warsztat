import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,trace_file_repair067 as m
from trace_file_fixture067 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():p=self.root/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t=TASK):return self.state.action("chat_send",{"text":t})["answer"]
 def test_actual_private_review_and_apply(self):
  self.assertIn("zgodny ostatni wiersz",self.send());key=next(iter(self.state.w.pending))
  self.assertNotIn("/private_example",str(self.state.w.pending[key]))
  self.assertEqual((self.root/"main.py").read_bytes(),FILES["main.py"])
  self.assertIn("Zapisano main.py",self.state.action("apply",{"id":key})["answer"])
  self.assertEqual((self.root/"main.py").read_bytes(),EXPECTED);self.assertEqual((self.root/"data/price.json").read_bytes(),FILES["data/price.json"])
  self.assertFalse(any("/private_example" in row[0] for row in self.mem.db.execute("SELECT content FROM chat_messages")))
 def test_stale_data(self):
  self.send();key=next(iter(self.state.w.pending));(self.root/"data/price.json").write_bytes(b"{}")
  with self.assertRaisesRegex(ValueError,"Plik źródłowy"):self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"main.py").read_bytes(),FILES["main.py"])
 def test_ambiguity(self):
  (self.root/"data/prse.json").write_bytes(b"{}")
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_unequal_trace(self):
  self.assertIn(m.BAD,self.send(TASK.replace('encoding="utf-8"','encoding="utf8"')));self.assertFalse(self.state.w.pending)
 def test_write_never_redirected(self):
  (self.root/"main.py").write_bytes(FILES["main.py"].replace(b'"r"',b'"w"'))
  self.assertIn(m.BAD,self.send(TASK.replace('"r"','"w"')));self.assertFalse(self.state.w.pending)
 def test_missing_now_exists(self):
  (self.root/"data/prce.json").write_bytes(b"{}")
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_dynamic_cwd_held(self):
  (self.root/"main.py").write_bytes(FILES["main.py"]+b'os.chdir("elsewhere")\n')
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_plain_paste_stays_read_only(self):
  self.assertIn("Traceback Python: FileNotFoundError",self.send(TASK.split("\n",1)[1]));self.assertFalse(self.state.w.pending)
 def test_late_stale_preserves_previous_verified_undo(self):
  from unittest.mock import patch
  p=self.root/"old.py";p.write_text("x=1\n")
  key=self.state.w.propose("old.py","x=2\n")["proposal"];self.state.action("apply",{"id":key})
  before=self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.send();key=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile;injected=[]
  def changed(*a,**kw):
   self.assertTrue(Path(kw["dir"]).samefile(self.root))
   handle=real(*a,**kw)
   (self.root/"data/price.json").write_bytes(FILES["data/price.json"]+b"\n# changed\n");injected.append(True)
   return handle
  try:
   with patch("agent.tempfile.NamedTemporaryFile",side_effect=changed):
    with self.assertRaisesRegex(ValueError,"Plik źródłowy"):self.state.action("apply",{"id":key})
  finally:self.assertEqual(injected,[True])
  self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
  self.assertEqual((self.root/"data/price.json").read_bytes(),FILES["data/price.json"]+b"\n# changed\n")
  self.assertEqual((self.root/"main.py").read_bytes(),FILES["main.py"])
 def test_unsupported_absolute_path_report_held_without_private_history(self):
  q=TASK.replace("data/prce.json","/private_example/data/prce.json")
  self.assertIn(m.BAD,self.send(q));self.assertFalse(self.state.w.pending)
  self.assertFalse(any("/private_example" in row[0] for row in self.mem.db.execute("SELECT content FROM chat_messages")))
