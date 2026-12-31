import os,tempfile,unittest,subprocess,shutil
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,agent,godot_start_goal069 as m
from godot_start_fixture069 import *
class GodotStart(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():
   f=self.root/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self,skip=()):
  for n,b in FILES.items():
   if n not in skip:self.assertEqual((self.root/n).read_bytes(),b,n)
 def proposal(self):
  a=self.send(GOAL);self.assertIn("jawne zależności startowe 1 → 0",a);self.assertIn("Zatwierdź zapis",a);self.assertEqual(len(self.state.w.pending),1);self.unchanged();return next(iter(self.state.w.pending))
 def test_actual_read_stale_save_undo(self):
  a=self.send(READ);self.assertIn("jawne zależności startowe 1 → 0",a);self.assertFalse(self.state.w.pending)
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
 def test_ambiguity_uid_dynamic_or_missing_secondary_held(self):
  s=FILES[TARGET].decode()
  exists=lambda x:x in FILES
  self.assertIsNone(m.select(s,set(FILES)|{"backup/Main.tscn"},exists))
  self.assertIsNone(m.select(s,set(FILES)|{"backup/main.tscn"},exists))
  for bad in [s.replace("res://old/main.tscn","uid://abc"),s.replace("res://old/main.tscn","res://../main.tscn"),s+"\n[application]\n",s.replace('run/main_scene=', 'run/main_loop_type="SceneTree"\nrun/main_scene='),s.replace('run/main_scene="res://old/main.tscn"','run/main_scene="res://old/main.tscn"\nrun/main_scene="res://other/main.tscn"')]:
   self.assertIsNone(m.select(bad,set(FILES),exists),bad)
  self.assertFalse(m.request(GOAL+" a potem uruchom projekt"))
  self.assertFalse(m.request("Dlaczego projekt Godot nie startuje"))
  p=self.root/OTHER;p.write_bytes(FILES[OTHER]+b'\nfunc unresolved():\n\tload(path)\n')
  self.assertIsNone(m.scan(self.state.chat,GOAL))
  p.write_bytes(FILES[OTHER]);(self.root/"scenes/main.tscn").write_bytes(FILES["scenes/main.tscn"].replace(b'res://ready.gd',b'res://missing.gd'))
  self.assertIsNone(m.scan(self.state.chat,GOAL))
 def test_actual_alt_autoload(self):
  for n in FILES:(self.root/n).unlink()
  for n,b in ALT.items():
   f=self.root/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
  a=self.send(ALT_GOAL);self.assertIn("Zatwierdź zapis",a);self.assertIn("Session",a);k=next(iter(self.state.w.pending));row=self.state.w.pending[k];self.assertEqual(row["path"],TARGET);self.assertEqual(row["text"].encode(),ALT_EXPECTED)
  self.state.action("apply",{"id":k});self.assertEqual((self.root/TARGET).read_bytes(),ALT_EXPECTED)
  for n,b in ALT.items():
   if n!=TARGET:self.assertEqual((self.root/n).read_bytes(),b)
 @unittest.skipUnless(shutil.which("godot") or os.getenv("BOB_GODOT_TEST_EXE"),"Trusted Godot binary unavailable; separate engine gate required")
 def test_trusted_actual_engine_before_after(self):
  exe=os.getenv("BOB_GODOT_TEST_EXE") or shutil.which("godot")
  for files,expected,marker,failed,goal in [(FILES,EXPECTED,b"BOB_START_OK",b"Failed loading scene: res://old/main.tscn",GOAL),(ALT,ALT_EXPECTED,b"BOB_AUTOLOAD_OK",b"Failed to instantiate an autoload",ALT_GOAL)]:
   with tempfile.TemporaryDirectory() as d:
    root=Path(d);project=root/"project";project.mkdir();home=root/"home";home.mkdir()
    for n,b in files.items():
     f=project/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
    env={**os.environ,"HOME":str(home),"USERPROFILE":str(home),"XDG_DATA_HOME":str(home/"data"),"XDG_CONFIG_HOME":str(home/"config"),"XDG_CACHE_HOME":str(home/"cache")}
    def run():return subprocess.run([exe,"--headless","--path",str(project),"--quit-after","2"],env=env,capture_output=True,timeout=60)
    before=run();output=before.stdout+before.stderr;self.assertIn(failed,output);self.assertNotIn(marker,output)
    # Only the actual Bob-derived edit in an isolated synthetic workspace.
    mem=Memory(":memory:")
    try:
     state=gui.State(Workspace(project),mem,gui.PhotoOnlyModel());r=m.scan(state.chat,goal);self.assertEqual(r[1].encode(),expected);(project/TARGET).write_bytes(r[1].encode())
    finally:mem.db.close()
    after=run();output=after.stdout+after.stderr;self.assertEqual(after.returncode,0,output);self.assertIn(marker,output);self.assertNotIn(b"ERROR:",output)
    for n,b in files.items():
     if n!=TARGET:self.assertEqual((project/n).read_bytes(),b)
    print("actual trusted Godot startup",failed.decode(),"->",marker.decode(),"; engine error absent; exact source files preserved")
