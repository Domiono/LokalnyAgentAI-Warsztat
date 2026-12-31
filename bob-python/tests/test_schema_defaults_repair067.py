import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,schema_defaults_repair067 as m
from schema_defaults_fixture067 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t=TASK):return self.state.action("chat_send",{"text":t})["answer"]
 def test_automatic_pair_review_and_exact_apply(self):
  self.assertIn("brakuje 2 wymaganych pól",self.send());key=next(iter(self.state.w.pending))
  self.assertEqual((self.root/"settings.json").read_bytes(),CONFIG)
  self.assertIn("Zapisano settings.json",self.state.action("apply",{"id":key})["answer"])
  self.assertEqual((self.root/"settings.json").read_bytes(),EXPECTED);self.assertEqual((self.root/"settings.schema.json").read_bytes(),SCHEMA)
 def test_ambiguity(self):
  (self.root/"other.json").write_bytes(CONFIG);(self.root/"other.schema.json").write_bytes(SCHEMA)
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_explicit_pair(self):
  (self.root/"other.json").write_bytes(CONFIG);(self.root/"other.schema.json").write_bytes(SCHEMA)
  self.assertIn("brakuje 2",self.send("Napraw JSON settings.json wedlug schematu settings.schema.json"))
 def test_missing_default_held(self):
  (self.root/"settings.schema.json").write_bytes(SCHEMA.replace(b',"default":true',b''))
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_wrong_type_held(self):
  (self.root/"settings.json").write_bytes(CONFIG.replace(b'"count": 3',b'"count": "three"'))
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_schema_default_wrong_type(self):
  (self.root/"settings.schema.json").write_bytes(SCHEMA.replace(b'"default":true',b'"default":"yes"'))
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_extra_constraint_held(self):
  (self.root/"settings.schema.json").write_bytes(SCHEMA.replace(b'"default":2',b'"default":2,"minimum":3'))
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_stale_schema(self):
  self.send();key=next(iter(self.state.w.pending));(self.root/"settings.schema.json").write_bytes(SCHEMA.replace(b'"default":2',b'"default":4'))
  with self.assertRaisesRegex(ValueError,"Konfiguracja, schemat"):self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"settings.json").read_bytes(),CONFIG)
 def test_late_stale_preserves_previous_verified_undo(self):
  from unittest.mock import patch
  p=self.root/"old.py";p.write_text("x=1\n")
  key=self.state.w.propose("old.py","x=2\n")["proposal"];self.state.action("apply",{"id":key})
  before=self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.send();key=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile;injected=[]
  def changed(*a,**kw):
   self.assertTrue(Path(kw["dir"]).samefile(self.root))
   handle=real(*a,**kw)
   (self.root/"settings.schema.json").write_bytes(SCHEMA.replace(b'"default":2',b'"default":4'));injected.append(True)
   return handle
  try:
   with patch("agent.tempfile.NamedTemporaryFile",side_effect=changed):
    with self.assertRaisesRegex(ValueError,"Konfiguracja, schemat"):self.state.action("apply",{"id":key})
  finally:self.assertEqual(injected,[True])
  self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
  self.assertEqual((self.root/"settings.schema.json").read_bytes(),SCHEMA.replace(b'"default":2',b'"default":4'))
  self.assertEqual((self.root/"settings.json").read_bytes(),CONFIG)
