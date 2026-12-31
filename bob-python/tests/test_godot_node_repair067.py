import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,godot_node_repair067 as m
from godot_node_fixture067 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self):return self.state.action("chat_send",{"text":TASK})["answer"]
 def test_actual_natural_stage_and_apply(self):
  self.assertIn("Znalazłem brakującą statyczną ścieżkę",self.send())
  self.assertEqual((self.root/"Menu.gd").read_bytes(),SCRIPT)
  key=next(iter(self.state.w.pending))
  self.assertIn("Zapisano Menu.gd",self.state.action("apply",{"id":key})["answer"])
  self.assertEqual((self.root/"Menu.gd").read_bytes(),EXPECTED)
  self.assertEqual((self.root/"Menu.tscn").read_bytes(),SCENE)
 def test_ambiguity(self):
  (self.root/"Menu.tscn").write_bytes(SCENE+b'[node name="PlayButtn" type="Button" parent="."]\n')
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_reused_script(self):
  (self.root/"Other.tscn").write_bytes(SCENE)
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_child_reuse(self):
  (self.root/"Menu.tscn").write_bytes(SCENE+b'script = ExtResource("1")\n')
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_stale_scene(self):
  self.send();key=next(iter(self.state.w.pending));(self.root/"Menu.tscn").write_bytes(SCENE.replace(b"PlayButton",b"PlayButtn"))
  with self.assertRaisesRegex(ValueError,"Scena, skrypty"):self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"Menu.gd").read_bytes(),SCRIPT)
 def test_nested_same_parent(self):
  (self.root/"Menu.tscn").write_bytes(SCENE.replace(b'[node name="PlayButton" type="Button" parent="."]',b'[node name="HUD" type="Control" parent="."]\n[node name="PlayButton" type="Button" parent="HUD"]'))
  (self.root/"Menu.gd").write_bytes(SCRIPT.replace(b'PlayButon',b'HUD/PlayButon'))
  self.assertIn("HUD/PlayButton",self.send())
 def test_uid_held(self):
  (self.root/"Menu.tscn").write_bytes(SCENE.replace(b'type="Script"',b'type="Script" uid="uid://example"'))
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_intentional_optional_path_not_repaired(self):
  (self.root/"Menu.gd").write_bytes(SCRIPT.replace(b'get_node(',b'get_node_or_null('))
  self.assertNotIn("Znalazłem brakującą",self.send());self.assertFalse(self.state.w.pending)
 def test_late_stale_preserves_previous_verified_undo(self):
  from unittest.mock import patch
  p=self.root/"old.py";p.write_text("x=1\n")
  key=self.state.w.propose("old.py","x=2\n")["proposal"];self.state.action("apply",{"id":key})
  before=self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.send();key=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile;injected=[]
  def changed(*a,**kw):
   self.assertTrue(Path(kw["dir"]).samefile(self.root))
   handle=real(*a,**kw)
   (self.root/"Menu.tscn").write_bytes(SCENE+b"\n; changed\n");injected.append(True)
   return handle
  try:
   with patch("agent.tempfile.NamedTemporaryFile",side_effect=changed):
    with self.assertRaisesRegex(ValueError,"Scena, skrypty"):self.state.action("apply",{"id":key})
  finally:self.assertEqual(injected,[True])
  self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
  self.assertEqual((self.root/"Menu.tscn").read_bytes(),SCENE+b"\n; changed\n")
  self.assertEqual((self.root/"Menu.gd").read_bytes(),SCRIPT)
