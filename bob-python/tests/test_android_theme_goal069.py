from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,android_theme_goal069 as a
from android_theme_fixture069 import *
import tempfile,unittest
class AndroidTheme(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def put(self,files):
  for k,v in files.items():p=self.root/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self,files,skip=()):
  for n,b in files.items():
   if n not in skip:self.assertEqual((self.root/n).read_bytes(),b,n)
 def test_two_layouts_exact_apply_and_undo(self):
  for files,path,goal,expected in ((FILES,"AndroidManifest.xml",GOAL,EXPECTED),(SECOND_FILES,"app/src/main/AndroidManifest.xml",SECOND_GOAL,SECOND_EXPECTED)):
   self.put(files);answer=self.send(goal);self.assertIn("nieistniejący zasób",answer);self.unchanged(files)
   key=next(iter(self.state.w.pending));self.assertIn("android_theme069",self.state.w.pending[key]);self.assertIn("Zapisano",self.state.action("apply",{"id":key})["answer"]);self.assertEqual((self.root/path).read_bytes(),expected);self.unchanged(files,[path])
   self.state.undo.propose(self.state.w);self.state.action("apply",{"id":next(iter(self.state.w.pending))});self.unchanged(files)
   for n in files:(self.root/n).unlink()
 def test_readonly_and_generic_xml_forbidden(self):
  self.put(FILES);self.assertIn("Tylko sprawdziłem",self.send(READ));self.assertFalse(self.state.w.pending);self.unchanged(FILES)
  with self.assertRaises(ValueError):self.state.w.propose("AndroidManifest.xml",EXPECTED.decode())
  (self.root/"AndroidManifest.xml").write_bytes(EXPECTED);self.assertIsNone(a.handle(self.state.chat,GOAL))
 def test_ambiguous_variant_dtd_and_mixed_held(self):
  self.put(FILES);m=self.root/"AndroidManifest.xml";styles=self.root/"res/values/styles.xml"
  for b in (STYLES.replace(b"</resources>",b'<style name="AppTheen2"/></resources>'),STYLES.replace(b"</resources>",b'<style name="AppTheemX"/></resources>'),STYLES.replace(b"</resources>",b'<item type="style" name="AppTheem">@style/AppTheme</item></resources>'),b'<!DOCTYPE resources SYSTEM "file:///etc/passwd">'+STYLES):
   styles.write_bytes(b);self.assertIn(a.HOLD,self.send(GOAL));self.assertFalse(self.state.w.pending)
  styles.write_bytes(STYLES);p=self.root/"res/values-night/styles.xml";p.parent.mkdir();p.write_bytes(STYLES);self.assertIn(a.HOLD,self.send(GOAL));self.assertFalse(self.state.w.pending);p.unlink()
  m.write_bytes(M.replace(b"/></manifest>",b'><activity android:theme="@style/Other"/></application></manifest>'));self.assertIn(a.HOLD,self.send(GOAL));self.assertFalse(self.state.w.pending)
  self.assertFalse(a.request(GOAL+" a potem wyslij na Github"))
 def test_gradle_dependency_or_extra_manifest_held(self):
  self.put(SECOND_FILES);p=self.root/"app/build.gradle";p.write_bytes(SECOND_FILES["app/build.gradle"].replace(b"dependencies {}",b'dependencies { implementation "example:lib:1" }'))
  self.assertIn(a.HOLD,self.send(SECOND_GOAL));self.assertFalse(self.state.w.pending)
  p.write_bytes(SECOND_FILES["app/build.gradle"]);extra=self.root/"app/src/debug/AndroidManifest.xml";extra.parent.mkdir();extra.write_bytes(M)
  self.assertIn(a.HOLD,self.send(SECOND_GOAL));self.assertFalse(self.state.w.pending)
 def test_stale_resource_and_late_preserves_undo(self):
  self.put(FILES);notes=self.root/"notes.txt";notes.write_text("before")
  key=self.state.w.propose("notes.txt","after")["proposal"];self.state.action("apply",{"id":key});prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  self.assertIn("nieistniejący zasób",self.send(GOAL));key=next(iter(self.state.w.pending))
  style=self.root/"res/values/styles.xml";style.write_bytes(STYLES+b"\n")
  with self.assertRaisesRegex(ValueError,"Manifest, zasoby"):self.state.action("apply",{"id":key})
  self.unchanged(FILES,["res/values/styles.xml"]);style.write_bytes(STYLES)
  prepare=self.state.undo.prepare
  def race(*args,**kw):
   v=prepare(*args,**kw);style.write_bytes(STYLES+b"\n");return v
  with patch.object(self.state.undo,"prepare",side_effect=race):
   with self.assertRaisesRegex(ValueError,"Manifest, zasoby"):self.state.action("apply",{"id":key})
  self.unchanged(FILES,["res/values/styles.xml"]);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone(),prior)
