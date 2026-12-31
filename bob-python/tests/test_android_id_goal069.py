from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,android_id_goal069 as a
from android_id_fixture069 import *
import tempfile,unittest
class AndroidId(unittest.TestCase):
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
 def test_two_layouts_exact_apply_undo(self):
  for files,path,goal,expected in ((FILES,PATH,GOAL,EXPECTED),(SECOND_FILES,SECOND_PATH,SECOND_GOAL,SECOND_EXPECTED)):
   self.put(files);answer=self.send(goal);self.assertIn("nieistniejącego identyfikatora widoku",answer);self.unchanged(files)
   key=next(iter(self.state.w.pending));self.assertIn("android_id069",self.state.w.pending[key]);self.assertIn("Zapisano",self.state.action("apply",{"id":key})["answer"]);self.assertEqual((self.root/path).read_bytes(),expected);self.unchanged(files,[path])
   self.state.undo.propose(self.state.w);self.state.action("apply",{"id":next(iter(self.state.w.pending))});self.unchanged(files)
   for n in files:(self.root/n).unlink()
 def test_readonly_and_existing_id(self):
  self.put(FILES);self.assertIn("Tylko sprawdziłem",self.send(READ));self.assertFalse(self.state.w.pending);self.unchanged(FILES)
  # Another resource really defines old name; Java symbol may compile, do not rename.
  p=self.root/"res/values/ids.xml";p.parent.mkdir();p.write_bytes(b'<resources><item name="stauts_label" type="id"/></resources>')
  self.assertIsNone(a.handle(self.state.chat,GOAL));self.assertFalse(self.state.w.pending)
  p.unlink();(self.root/PATH).write_bytes(EXPECTED);self.assertIsNone(a.handle(self.state.chat,GOAL))
 def test_wrong_widget_variant_and_include_held(self):
  self.put(FILES);layout=self.root/"res/layout/screen.xml"
  cases=(LAYOUT.replace(b"TextView",b"Button"),LAYOUT.replace(b"</LinearLayout>",b'<TextView android:id="@+id/stauts_labe1"/></LinearLayout>'),LAYOUT.replace(b"</LinearLayout>",b'<include layout="@layout/other"/></LinearLayout>'),b'<!DOCTYPE LinearLayout SYSTEM "file:///etc/passwd">'+LAYOUT)
  for raw in cases:
   layout.write_bytes(raw);self.assertIn(a.HOLD,self.send(GOAL));self.assertFalse(self.state.w.pending)
  layout.write_bytes(LAYOUT);p=self.root/"res/layout-land/screen.xml";p.parent.mkdir();p.write_bytes(LAYOUT);self.assertIn(a.HOLD,self.send(GOAL));self.assertFalse(self.state.w.pending)
 def test_dynamic_duplicate_source_and_mixed_held(self):
  self.put(FILES);source=self.root/PATH
  for raw in (JAVA.replace(b"import android.os.Bundle;",b"import android.R;\r\nimport android.os.Bundle;"),JAVA.replace(b"label.setText",b"getResources().getIdentifier(\"x\",\"id\",getPackageName());\r\n  label.setText"),JAVA.replace(b"label.setText",b"setContentView(R.layout.other);\r\n  label.setText"),JAVA.replace(b"R.id.stauts_label",b"R.id.stauts_label + R.id.other_id")):
   source.write_bytes(raw);self.assertIn(a.HOLD,self.send(GOAL));self.assertFalse(self.state.w.pending)
  source.write_bytes(JAVA);self.assertFalse(a.request(GOAL+" a potem wyslij na Github"))
  # Comment-only reference must never count as a missing ID.
  source.write_bytes(EXPECTED+b"// R.id.stauts_label\n");self.assertIsNone(a.handle(self.state.chat,GOAL))
 def test_stale_layout_and_late_preserves_previous_undo(self):
  self.put(FILES);notes=self.root/"notes.txt";notes.write_text("before")
  key=self.state.w.propose("notes.txt","after")["proposal"];self.state.action("apply",{"id":key});prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  self.assertIn("nieistniejącego identyfikatora",self.send(GOAL));key=next(iter(self.state.w.pending));layout=self.root/"res/layout/screen.xml";layout.write_bytes(LAYOUT+b"\n")
  with self.assertRaisesRegex(ValueError,"Kod, układ"):self.state.action("apply",{"id":key})
  self.unchanged(FILES,["res/layout/screen.xml"]);layout.write_bytes(LAYOUT)
  prepare=self.state.undo.prepare
  def race(*args,**kw):
   v=prepare(*args,**kw);layout.write_bytes(LAYOUT+b"\n");return v
  with patch.object(self.state.undo,"prepare",side_effect=race):
   with self.assertRaisesRegex(ValueError,"Kod, układ"):self.state.action("apply",{"id":key})
  self.unchanged(FILES,["res/layout/screen.xml"]);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone(),prior)
