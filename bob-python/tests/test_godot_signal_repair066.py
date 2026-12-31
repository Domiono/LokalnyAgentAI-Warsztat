import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,godot_signal_repair066 as m
from godot_signal_fixture066 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t=TASK):return self.state.action("chat_send",{"text":t})["answer"]
 def test_natural_stage_and_apply(self):
  self.assertIn("Znalazłem przerwane połączenie",self.send())
  self.assertEqual((self.root/"Menu.tscn").read_bytes(),SCENE)
  key=next(iter(self.state.w.pending))
  self.assertIn("Zapisano Menu.tscn",self.state.action("apply",{"id":key})["answer"])
  self.assertEqual((self.root/"Menu.tscn").read_bytes(),EXPECTED)
  self.assertEqual((self.root/"Menu.gd").read_bytes(),SCRIPT)
 def test_stale_target_script(self):
  self.send();key=next(iter(self.state.w.pending));(self.root/"Menu.gd").write_bytes(SCRIPT.replace(b"calls += 1",b"calls += 2"))
  with self.assertRaisesRegex(ValueError,"Scena, skrypty"):self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"Menu.tscn").read_bytes(),SCENE)
 def test_ambiguity(self):
  (self.root/"Other.tscn").write_bytes(SCENE)
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_wrong_arity(self):
  (self.root/"Menu.gd").write_bytes(SCRIPT.replace(b"pressed()",b"pressed(value)"))
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_inheritance_held(self):
  (self.root/"Menu.gd").write_bytes(SCRIPT.replace(b"extends Control",b'extends "res://Parent.gd"'))
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_timer(self):
  (self.root/"Menu.tscn").write_bytes(SCENE.replace(b'Button"',b'Timer"').replace(b'pressed"',b'timeout"').replace(b'presed"',b'timeot"'))
  (self.root/"Menu.gd").write_bytes(SCRIPT.replace(b'pressed',b'timeout'))
  self.assertIn("Play.timeout",self.send("Czasomierz nie działa, napraw"))
 def test_existing_callback_no_mutation(self):
  (self.root/"Menu.tscn").write_bytes(EXPECTED)
  self.assertNotIn("Znalazłem przerwane",self.send());self.assertFalse(self.state.w.pending)
 def test_narrow_scope_and_exact_undo(self):
  with self.assertRaises(ValueError):self.state.w.propose("Menu.tscn","arbitrary scene content")
  self.send();key=next(iter(self.state.w.pending))
  self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"Menu.tscn").read_bytes(),EXPECTED)
  self.state.action("chat_send",{"text":"Cofnij ostatnią poprawkę"})
  key=next(iter(self.state.w.pending));self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"Menu.tscn").read_bytes(),SCENE)
  with self.assertRaises(ValueError):self.state.w.propose("Menu.tscn","arbitrary scene content")
 def test_custom_signal_arity(self):
  (self.root/"Menu.tscn").write_bytes(SCENE.replace(b'type="Button"',b'type="Control"').replace(b'signal="pressed"',b'signal="selected"').replace(b'presed"',b'selectd"').replace(b'[node name="Play" type="Control" parent="."]',b'[node name="Play" type="Control" parent="."]\nscript = ExtResource("2")').replace(b'[node name="Menu"',b'[ext_resource type="Script" path="res://Play.gd" id="2"]\n[node name="Menu"'))
  (self.root/"Play.gd").write_bytes(b"extends Control\nsignal selected(index: int)\n")
  (self.root/"Menu.gd").write_bytes(SCRIPT.replace(b'pressed()',b'selected(index: int)'))
  self.assertIn("Play.selected",self.send("Popraw sygnał, nie działa"))
 def test_final_scope_recheck_before_replace(self):
  from unittest.mock import patch
  import tempfile
  self.send();key=next(iter(self.state.w.pending))
  real=tempfile.NamedTemporaryFile
  injected=[]
  def changed(*a,**kw):
   destination=Path(kw["dir"])
   self.assertTrue(destination.samefile(self.root),"Race hook did not target the selected project")
   self.assertTrue(destination.samefile(self.state.w.root),"Race hook did not target the actual workspace")
   print("late-race fixture: lexical directory equality =",destination==self.root,"physical identity = True",flush=True)
   handle=real(*a,**kw)
   try:
    (self.root/"Menu.gd").write_bytes(SCRIPT+b"\n# zmiana\n")
    injected.append(True)
    return handle
   except BaseException:
    handle.close()
    Path(handle.name).unlink(missing_ok=True)
    raise
  try:
   with patch("agent.tempfile.NamedTemporaryFile",side_effect=changed):
    with self.assertRaisesRegex(ValueError,"Scena, skrypty"):self.state.action("apply",{"id":key})
  finally:
   self.assertEqual(injected,[True],"Late-race mutation must actually execute exactly once")

  self.assertEqual((self.root/"Menu.gd").read_bytes(),SCRIPT+b"\n# zmiana\n")
  self.assertEqual((self.root/"Menu.tscn").read_bytes(),SCENE)

 def test_uid_resource_not_assumed(self):
  (self.root/"Menu.tscn").write_bytes(SCENE.replace(b'type="Script" ',b'type="Script" uid="uid://example" '))
  self.assertIn(m.HOLD,self.send());self.assertFalse(self.state.w.pending)
 def test_late_stale_preserves_previous_verified_undo(self):
  from unittest.mock import patch
  import tempfile
  p=self.root/"old.py";p.write_text("x=1\n")
  key=self.state.w.propose("old.py","x=2\n")["proposal"];self.state.action("apply",{"id":key})
  before=self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.send();key=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile
  injected=[]
  def changed(*a,**kw):
   destination=Path(kw["dir"])
   self.assertTrue(destination.samefile(self.root),"Race hook did not target the selected project")
   self.assertTrue(destination.samefile(self.state.w.root),"Race hook did not target the actual workspace")
   print("late-race fixture: lexical directory equality =",destination==self.root,"physical identity = True",flush=True)
   handle=real(*a,**kw)
   try:
    (self.root/"Menu.gd").write_bytes(SCRIPT+b"\n# changed\n")
    injected.append(True)
    return handle
   except BaseException:
    handle.close()
    Path(handle.name).unlink(missing_ok=True)
    raise
  try:
   with patch("agent.tempfile.NamedTemporaryFile",side_effect=changed):
    with self.assertRaisesRegex(ValueError,"Scena, skrypty"):self.state.action("apply",{"id":key})
  finally:
   self.assertEqual(injected,[True],"Late-race mutation must actually execute exactly once")

  self.assertEqual((self.root/"Menu.gd").read_bytes(),SCRIPT+b"\n# changed\n")
  self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
  self.assertEqual((self.root/"Menu.tscn").read_bytes(),SCENE)
