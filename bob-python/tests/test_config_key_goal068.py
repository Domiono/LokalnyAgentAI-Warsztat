import tempfile,unittest,subprocess,sys
from pathlib import Path
from unittest.mock import patch
import gui,config_key_goal068 as cfg
from agent import Workspace,Memory
from config_key_fixture068 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def put(self,files):
  for k,v in files.items():(self.root/k).write_bytes(v)
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_two_natural_config_goals_preserve_custom_values_actual_runtime(self):
  for i,(files,goal,path,old,new) in enumerate(CASES):
   if i:
    for k in AUDIO:(self.root/k).unlink()
   self.put(files)
   script="from audio_loader import audio_volume;print(audio_volume())" if i==0 else "from save_loader import save_destination;print(save_destination())"
   before=subprocess.run([sys.executable,"-B","-c",script],cwd=self.root,capture_output=True,text=True)
   self.assertNotEqual(before.returncode,0);self.assertIn("KeyError",before.stderr)
   a=self.send(goal);self.assertIn("Istniejący schemat",a);self.assertIn("wyłącznie nazwy",a)
   k=next(iter(self.state.w.pending));self.assertEqual(self.state.w.pending[k]["schema_defaults067"]["kind"],"config_key068")
   self.assertEqual((self.root/path).read_bytes(),files[path]);self.state.action("apply",{"id":k})
   self.assertEqual((self.root/path).read_bytes(),files[path].replace(old,new))
   after=subprocess.run([sys.executable,"-B","-c",script],cwd=self.root,capture_output=True,text=True,check=True)
   self.assertEqual(after.stdout.strip(),"73" if i==0 else "folder-moj")
   self.assertEqual({k:(self.root/k).read_bytes() for k in files if k!=path},{k:v for k,v in files.items() if k!=path})
 def test_readonly_and_ambiguous_extra_fields_held(self):
  self.put(AUDIO);a=self.send("Dźwięk nie działa, tylko sprawdź");self.assertIn("zachowując obecną wartość",a);self.assertFalse(self.state.w.pending)
  self.put({"audio.json":b'{"voluem": 73, "volme": 52, "muted": false}'})
  self.assertIn(cfg.HOLD,self.send(CASES[0][1]));self.assertFalse(self.state.w.pending)
 def test_old_key_referenced_elsewhere_held(self):
  self.put({**AUDIO,"legacy_audio.py":b'def audio_legacy():\n    return "voluem"\n'})
  a=self.send(CASES[0][1]);self.assertIn("inne odwołanie",a);self.assertFalse(self.state.w.pending)
 def test_type_mismatch_and_dynamic_reader_held(self):
  self.put({**AUDIO,"audio.json":b'{"voluem": "loud", "muted": false}'})
  self.assertIn(cfg.HOLD,self.send(CASES[0][1]));self.assertFalse(self.state.w.pending)
  self.put({**AUDIO,"audio_loader.py":AUDIO["audio_loader.py"].replace(b'["volume"]',b'[input()]')})
  self.assertIsNone(cfg.request(self.state.chat,CASES[0][1],"diagnosis"));self.assertFalse(self.state.w.pending)
 def test_unrelated_goal_not_claimed(self):
  self.put(AUDIO);self.assertIsNone(cfg.request(self.state.chat,"Włosy postaci drgają, popraw","diagnosis"));self.assertFalse(self.state.w.pending)
 def test_late_schema_drift_no_save_and_previous_undo(self):
  self.put(AUDIO);self.put({"unrelated.py":b"x=1\n"})
  k=self.state.w.propose("unrelated.py","x=2\n")["proposal"];self.state.action("apply",{"id":k});prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  self.assertIn("wyłącznie nazwy",self.send(CASES[0][1]));k=next(iter(self.state.w.pending))
  old_prepare=self.state.undo.prepare
  def race(*args,**kwargs):
   value=old_prepare(*args,**kwargs);self.put({"audio.schema.json":AUDIO["audio.schema.json"].replace(b'"volume":{"type":"number"}',b'"volume":{"type":"string"}')});return value
  with patch.object(self.state.undo,"prepare",side_effect=race):
   with self.assertRaisesRegex(ValueError,"Konfiguracja, schemat"):self.state.action("apply",{"id":k})
  self.assertEqual((self.root/"audio.json").read_bytes(),AUDIO["audio.json"]);self.assertEqual(prior,self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone())

 def test_config_proof_precedes_unsupported_related_test(self):
  self.put({**AUDIO,"test_audio.py":b"from audio_loader import audio_volume\n\ndef test_audio():\n    assert audio_volume() == 73\n"})
  self.assertIn("wyłącznie nazwy",self.send(CASES[0][1]));k=next(iter(self.state.w.pending))
  self.state.action("apply",{"id":k});self.assertEqual((self.root/"audio.json").read_bytes(),AUDIO["audio.json"].replace(b'"voluem"',b'"volume"'))
