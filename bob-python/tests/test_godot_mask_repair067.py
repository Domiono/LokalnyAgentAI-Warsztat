import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,godot_mask_repair067 as m
from godot_mask_fixture067 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name);self.p=self.root/"arena.tscn";self.p.write_bytes(SCENE)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t=TASK):return self.state.action("chat_send",{"text":t})["answer"]
 def test_actual_review_and_apply(self):
  self.assertIn("Potwierdziłem brak bitu",self.send());key=next(iter(self.state.w.pending));self.assertEqual(self.p.read_bytes(),SCENE)
  self.assertIn("Zapisano arena.tscn",self.state.action("apply",{"id":key})["answer"]);self.assertEqual(self.p.read_bytes(),EXPECTED)
 def test_held_multibit(self):
  self.p.write_bytes(SCENE.replace(b"collision_layer = 2",b"collision_layer = 6"));self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_held_disabled(self):
  self.p.write_bytes(SCENE.replace(b'shape = SubResource("RectangleShape2D_floor")',b'disabled = true\nshape = SubResource("RectangleShape2D_floor")'));self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_held_other_collision_body(self):
  self.p.write_bytes(SCENE+b'\n[node name="Inny" type="StaticBody2D" parent="."]\n');self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_held_existing_mask(self):
  self.p.write_bytes(EXPECTED);self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_held_script(self):
  self.p.write_bytes(SCENE.replace(b'[node name="Arena" type="Node2D"]',b'[node name="Arena" type="Node2D"]\nscript = ExtResource("1")'));self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_stale_scene(self):
  self.send();key=next(iter(self.state.w.pending));changed=SCENE+b"\n; modified\n";self.p.write_bytes(changed)
  with self.assertRaisesRegex(ValueError,"Scena lub zakres"):self.state.action("apply",{"id":key})
  self.assertEqual(self.p.read_bytes(),changed)
 def test_late_stale_preserves_previous_verified_undo(self):
  (self.root/"old.py").write_text("x=1\n");k=self.state.w.propose("old.py","x=2\n")["proposal"];self.state.action("apply",{"id":k})
  before=self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.send();k=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile;injected=[];changed=SCENE+b"\n; modified\n"
  def mutate(*a,**kw):
   self.assertTrue(Path(kw["dir"]).samefile(self.root));handle=real(*a,**kw);self.p.write_bytes(changed);injected.append(True);return handle
  with patch("agent.tempfile.NamedTemporaryFile",side_effect=mutate):
   with self.assertRaisesRegex(ValueError,"Scena lub zakres|Plik zmienił się przed zapisem"):self.state.action("apply",{"id":k})
  self.assertEqual(injected,[True]);self.assertEqual(self.p.read_bytes(),changed);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
