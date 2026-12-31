import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,agent,android_activity_goal069 as m
from android_activity_fixture069 import *
class AndroidActivity(unittest.TestCase):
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
  a=self.send(GOAL);self.assertIn("istniejący ekran",a);self.assertIn("exported=false",a);self.assertIn("Zatwierdź zapis",a);self.assertEqual(len(self.state.w.pending),1);self.unchanged();return next(iter(self.state.w.pending))
 def test_actual_read_stale_save_undo(self):
  a=self.send(READ);self.assertIn("istniejący ekran",a);self.assertFalse(self.state.w.pending)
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
 def test_ambiguity_dynamic_and_exported_safety(self):
  s={n:b.decode() for n,b in FILES.items()}
  for p in ["app/src/debug/AndroidManifest.xml","lib/x.jar","src/pl/bob/qaactivity/Extra.kt"]:
   self.assertIsNone(m.inspect(sorted(s)+[p],s))
  for bad in [s[TARGET].replace('android:label="QA Screen"','android:label="QA Screen" android:enabled="false"'),s[TARGET].replace('<application','<application android:permission="example.permission"'),EXPECTED.decode(),s[TARGET].replace('</application>','<activity-alias android:name=".Alias" android:targetActivity=".MainActivity"/>\n    </application>')]:
   self.assertIsNone(m.inspect(sorted(s),{**s,TARGET:bad}),bad)
  for bad in [s[CALLER].replace("DetailsActivity.class","Unknown.class"),s[CALLER].replace("new Intent(this, DetailsActivity.class)","new Intent().setClassName(\"x\",\"y\")"),s[CALLER].replace("import android.content.Intent;","import android.content.Intent; import other.Intent;")]:
   self.assertIsNone(m.inspect(sorted(s),{**s,CALLER:bad}),bad)
  for bad in [s[OTHER].replace("extends Activity","extends Object"),s[OTHER].replace("public class","public abstract class"),s[OTHER].replace("public class","class")]:
   self.assertIsNone(m.inspect(sorted(s),{**s,OTHER:bad}),bad)
  self.assertFalse(m.request(GOAL+" a potem zainstaluj APK"))
 def test_actual_alt_gradle_scope(self):
  for n in FILES:(self.root/n).unlink()
  for n,b in ALT.items():
   f=self.root/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
  a=self.send(GOAL);self.assertIn("Zatwierdź zapis",a);self.assertIn("PreviewActivity",a);k=next(iter(self.state.w.pending));row=self.state.w.pending[k];self.assertEqual(row["path"],ALT_TARGET);self.assertEqual(row["text"].encode(),ALT_EXPECTED)
  self.state.action("apply",{"id":k});self.assertEqual((self.root/ALT_TARGET).read_bytes(),ALT_EXPECTED)
  for n,b in ALT.items():
   if n!=ALT_TARGET:self.assertEqual((self.root/n).read_bytes(),b)

 def test_trusted_actual_signed_apk_manifest_pair(self):
  from android_activity_build_fixture069 import build_pair
  from docx_program069 import toolchain
  import subprocess,re,contextlib
  def java_ok(tc):
   if tc is None:return False
   p=subprocess.run([str(tc["java"]),"-version"],capture_output=True,timeout=10)
   version=re.search(rb'version "(\d+)',p.stderr+p.stdout)
   return p.returncode==0 and version is not None and int(version[1])>=17
  tc=toolchain()
  # Some Windows runners default to JDK 8 even if a JDK 21 is installed.
  # Use an already configured local JDK 21 only for this synthetic QA build.
  env=patch.dict(os.environ,{"JAVA_HOME":os.environ["JAVA_HOME_21_X64"]}) if not java_ok(tc) and os.environ.get("JAVA_HOME_21_X64") else contextlib.nullcontext()
  with env:
   if not java_ok(toolchain()):self.skipTest("Trusted QA SDK/JDK 17+ unavailable; mandatory native Android gate builds pair.")
   with tempfile.TemporaryDirectory() as d:
    r=build_pair(Path(d))
    self.assertEqual(r["before"]["dex_sha"],r["after"]["dex_sha"])
    self.assertFalse(r["before"]["internal_activity_present"]);self.assertTrue(r["after"]["internal_activity_present"])
