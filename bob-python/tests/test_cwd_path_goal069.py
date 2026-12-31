import tempfile,unittest,subprocess,sys
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,agent,cwd_path_goal069 as m
from cwd_path_fixture069 import *
class CwdPath(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self,skip=()):
  for n,b in FILES.items():
   if n not in skip:self.assertEqual((self.root/n).read_bytes(),b,n)
 def proposal(self):
  a=self.send(GOAL);self.assertIn("odczyt zależy od katalogu uruchomienia",a);self.assertIn("Zatwierdź zapis",a);self.assertEqual(len(self.state.w.pending),1);self.unchanged();return next(iter(self.state.w.pending))
 def test_actual_read_stale_save_undo(self):
  a=self.send(READ);self.assertIn("odczyt zależy od katalogu uruchomienia",a);self.assertFalse(self.state.w.pending)
  k=self.proposal();p=self.root/ASSET;p.write_bytes(FILES[ASSET]+b" ")
  with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":k})
  self.unchanged([ASSET]);p.write_bytes(FILES[ASSET])
  self.assertIn("Zapisano",self.state.action("apply",{"id":k})["answer"]);self.assertEqual((self.root/TARGET).read_bytes(),EXPECTED);self.unchanged([TARGET])
  self.state.undo.propose(self.state.w);self.state.action("apply",{"id":next(iter(self.state.w.pending))});self.unchanged()
 def test_actual_late_stale_preserves_previous_undo(self):
  notes=self.root/"notes.txt";notes.write_text("before")
  k=self.state.w.propose("notes.txt","after")["proposal"];self.state.action("apply",{"id":k});prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  k=self.proposal();p=self.root/ASSET;original=agent.tempfile.NamedTemporaryFile
  def race(*args,**kwargs):
   temp=original(*args,**kwargs);p.write_bytes(FILES[ASSET]+b" ");return temp
  with patch.object(agent.tempfile,"NamedTemporaryFile",side_effect=race):
   with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":k})
  self.unchanged([ASSET]);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone(),prior)
 def test_ambiguity_and_unsupported(self):
  s={TARGET:FILES[TARGET].decode(), "other.py":FILES["other.py"].decode()}
  self.assertIsNone(m.select(s,set(FILES)|{"other/settings.json"}))
  self.assertIsNone(m.select(s,set(FILES)|{"pathlib.py"}))
  self.assertIsNone(m.select(s,set(FILES)-{ASSET}))
  for b in [s[TARGET].replace('"r"','"w"'),s[TARGET].replace('"settings.json"','"../settings.json"'),s[TARGET].replace('"settings.json"','path'),s[TARGET]+"\nopen('x')\n",s[TARGET].replace("as fp","as Path")]:
   self.assertIsNone(m.shape(b),b)
  self.assertFalse(m.request(GOAL+" a potem wyślij na GitHub"))
 def test_trusted_runtime_both_cwd(self):
  # Only frozen synthetic files, never run source selected by a real project.
  for files,path,asset,result,expected in [(FILES,TARGET,ASSET,'read_settings()',EXPECTED),(ALT,ALT_TARGET,ALT_ASSET,'labels',ALT_EXPECTED)]:
   with tempfile.TemporaryDirectory() as d:
    root=Path(d);project=root/"project";project.mkdir();elsewhere=root/"elsewhere";elsewhere.mkdir()
    for n,b in files.items():
     f=project/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
    src=project/path
    payload="import runpy,sys; scope=runpy.run_path(sys.argv[1]); print(scope['"+result.removesuffix('()')+"']"+("()" if result.endswith("()") else "")+",end='')"
    def run(cwd):return subprocess.run([sys.executable,"-I","-c",payload,str(src)],cwd=cwd,capture_output=True,timeout=10)
    before=run(src.parent);self.assertEqual(before.returncode,0,before.stderr);self.assertEqual(before.stdout.replace(b"\r\n",b"\n"),files[asset])
    wrong=run(elsewhere);self.assertNotEqual(wrong.returncode,0);self.assertIn(b"FileNotFoundError",wrong.stderr)
    selected=m.select({n:b.decode() for n,b in files.items() if n.endswith(".py")},set(files));self.assertEqual(selected[2].encode(),expected);src.write_bytes(expected)
    for cwd in [src.parent,elsewhere]:
     r=run(cwd);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(r.stdout.replace(b"\r\n",b"\n"),files[asset])
    print("actual trusted fixture",path,"original cwd PASS, other cwd FAIL -> both PASS; asset unchanged")
    self.assertEqual((project/asset).read_bytes(),files[asset])
 def test_actual_alt_existing_import(self):
  for n in FILES:(self.root/n).unlink()
  for n,b in ALT.items():
   f=self.root/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
  a=self.send(GOAL);self.assertIn("Zatwierdź zapis",a);k=next(iter(self.state.w.pending));row=self.state.w.pending[k];self.assertEqual(row["path"],ALT_TARGET);self.assertEqual(row["text"].encode(),ALT_EXPECTED)
  self.state.action("apply",{"id":k});self.assertEqual((self.root/ALT_TARGET).read_bytes(),ALT_EXPECTED)
