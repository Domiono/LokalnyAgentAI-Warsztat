from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,godot_signal_repair066 as signal,missing_signal_goal068 as a
from missing_signal_fixture068 import *
import tempfile,unittest
class MissingSignal(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def put(self,files):
  for k,v in files.items():(self.root/k).write_bytes(v)
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self,files,skip=()):
  for n,b in files.items():
   if n not in skip:self.assertEqual((self.root/n).read_bytes(),b,n)
 def proposal(self):
  answer=self.send(GOAL);self.assertIn("nie ma połączenia sygnału pressed",answer);self.assertIn("Kontrola statyczna, nie test silnika",answer)
  key=next(iter(self.state.w.pending));self.assertEqual(self.state.w.pending[key]["signal_repair066"]["kind"],"missing_signal068");return key
 def test_two_natural_goals_exact_scene_addition(self):
  for files,goal,expected,button in ((FILES,GOAL,EXPECTED,"Play"),(SECOND_FILES,SECOND_GOAL,SECOND_EXPECTED,"ContinueGame")):
   self.put(files);answer=self.send(goal);self.assertIn("przycisk "+button+" nie ma połączenia",answer);self.unchanged(files)
   key=next(iter(self.state.w.pending));self.assertIn("Zapisano Menu.tscn",self.state.action("apply",{"id":key})["answer"])
   self.unchanged(files,["Menu.tscn"]);self.assertEqual((self.root/"Menu.tscn").read_bytes(),expected)
 def test_readonly_and_existing_connection_not_duplicated(self):
  self.put(FILES);self.assertIn("Tylko sprawdziłem",self.send(READ));self.assertFalse(self.state.w.pending);self.unchanged(FILES)
  (self.root/"Menu.tscn").write_bytes(EXPECTED)
  self.assertIsNone(signal.handle(self.state.chat,GOAL));self.assertFalse(self.state.w.pending)
 def test_ambiguous_disabled_wrong_label_and_no_effect(self):
  self.put(FILES)
  for scene in (SCENE+b'\r\n[node name="Other" type="Button" parent="."]\r\n',SCENE.replace(b'text = "Play"',b'text = "Play"\r\ndisabled = true'),SCENE.replace(b'type="Label"',b'type="Node2D"'),SCENE.replace(b'text = "Ready"',b'text = "PLAY"')):
   (self.root/"Menu.tscn").write_bytes(scene);self.assertIn(a.HOLD,self.send(GOAL));self.assertFalse(self.state.w.pending)
 def test_dynamic_reused_autoload_and_wrong_callback(self):
  self.put(FILES);(self.root/"Other.tscn").write_bytes(SCENE);self.assertIn(a.HOLD,self.send(GOAL));self.assertFalse(self.state.w.pending);(self.root/"Other.tscn").unlink()
  (self.root/"project.godot").write_bytes(FILES["project.godot"]+b'\n[autoload]\nSingleton="*res://Auto.gd"\n');self.assertIn(a.HOLD,self.send(GOAL));self.assertFalse(self.state.w.pending)
  (self.root/"project.godot").write_bytes(FILES["project.godot"]);(self.root/"Menu.gd").write_bytes(SCRIPT.replace(b"_on_play_pressed",b"_on_other_pressed"));self.assertIn(a.HOLD,self.send(GOAL));self.assertFalse(self.state.w.pending)
  (self.root/"Menu.gd").write_bytes(SCRIPT+b'func _ready():\n\t$Play.pressed.connect(_on_play_pressed)\n');self.assertIsNone(signal.handle(self.state.chat,GOAL));self.assertFalse(self.state.w.pending)
 def test_stale_script_and_late_preserves_prior_undo(self):
  self.put(FILES);extra=self.root/"notes.txt";extra.write_text("before")
  key=self.state.w.propose("notes.txt","after")["proposal"];self.state.action("apply",{"id":key})
  prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  key=self.proposal();script=self.root/"Menu.gd"
  script.write_bytes(SCRIPT+b"# changed\n")
  with self.assertRaisesRegex(ValueError,"Scena, skrypty"):self.state.action("apply",{"id":key})
  self.unchanged(FILES,["Menu.gd"]);script.write_bytes(SCRIPT)
  prepare=self.state.undo.prepare
  def race(*args,**kw):
   v=prepare(*args,**kw);script.write_bytes(SCRIPT+b"# late changed\n");return v
  with patch.object(self.state.undo,"prepare",side_effect=race):
   with self.assertRaisesRegex(ValueError,"Scena, skrypty"):self.state.action("apply",{"id":key})
  self.unchanged(FILES,["Menu.gd"]);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone(),prior)
if __name__=="__main__":unittest.main()
