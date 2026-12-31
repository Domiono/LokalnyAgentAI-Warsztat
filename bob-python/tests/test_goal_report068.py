"""Actual State produces a printable, immutable, bounded local audit artifact."""
import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,goal_report068 as r,goal_flow068 as g,natural_read_plan066 as legacy
from goal_report_fixture068 import FILES,check_doc
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class TestGoalReport(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})
 def goal(self):self.assertIn("3/3 ma odczyt",self.send("Sprawdź Dane.csv i Config.json i Dzwiek.wav")["answer"])
 def report(self,q):
  with patch.object(legacy,"step_report",side_effect=AssertionError("no fresh content")),patch.object(g,"preflight",side_effect=AssertionError("no new preflight")),patch("research.run",side_effect=AssertionError("no network")):return self.send(q)
 def doc(self,reply,partial=False):
  raw=reply["history"][-1]["goal_report_html"].encode()
  a=self.state.chat.last_anchor();self.assertEqual(check_doc(raw,partial),a[r.KEY]["html_sha"])
  return raw
 def test_natural_complete_printable_report_no_project_write(self):
  self.goal();before=g.lifecycle.load(g.ChatStore(self.state.chat))
  reply=self.report("Zrób z tego raport do druku")
  self.assertIn("3/3 odczytów potwierdzonych, 2 ustaleń",reply["answer"]);raw=self.doc(reply)
  self.assertEqual(g.lifecycle.load(g.ChatStore(self.state.chat)),before);self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
  self.assertEqual(set(x.name for x in self.root.iterdir()),set(FILES))
  # Repeat from the same historical plan produces exactly the same bytes.
  self.assertEqual(raw,self.doc(self.report("Zapisz wyniki jako raport")))
 def test_partial_report_explicit_unknown_suffix(self):
  self.assertIn("2/3 ma odczyt",self.send("Sprawdź Pack.zip i Miasto.glb")["answer"])
  reply=self.report("Przygotuj raport do druku");self.assertIn("2/3 odczytów",reply["answer"]);self.doc(reply,True)
 def test_mixed_external_pdf_no_artifact_or_progress(self):
  self.goal()
  for q in ["Zrób z tego raport i wyślij na GitHub","Zrób z tego raport, opublikuj","Zapisz raport w projekcie","Przygotuj raport w PDF"]:
   reply=self.report(q);self.assertIn("Mogę przygotować lokalny raport HTML",reply["answer"],q);self.assertNotIn("goal_report_html",reply["history"][-1])
 def test_historical_source_gone_still_exact_saved_artifact(self):
  self.goal();(self.root/"Config.json").unlink()
  raw=self.doc(self.report("Daj mi raport z tych pomiarów"));self.assertIn(b"Config.json",raw)
 def test_tampered_snapshot_cross_project_and_safe_escape(self):
  self.goal();reply=self.report("Zrób z tego raport")
  a=self.state.chat.last_anchor();self.assertIsNone(r.valid(a,"a"*64));a[r.KEY]["rows"][0]["report"]+="<script>alert(1)</script>"
  self.assertIsNone(r.valid(a,self.state.chat.project_key()))
  doc={**a[r.KEY]};doc["rows"]=[dict(row) for row in doc["rows"]];doc["rows"][0]["report"]+="& <img src=x onerror=alert(1)>"
  data=r.render(doc)
  self.assertNotIn("<script>",data);self.assertNotIn("<img src=",data);self.assertIn("&lt;script&gt;",data);self.assertIn("&amp; &lt;img",data)
 def test_persisted_history_reload_and_same_plan_continues(self):
  self.mem.db.close();db=self.root/"journal.sqlite";self.mem=Memory(str(db));self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  self.goal();raw=self.doc(self.report("Zrób raport"))
  self.mem.db.close();self.mem=Memory(str(db));self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  self.assertEqual(self.state.chat.history()[-1]["goal_report_html"].encode(),raw)
  self.assertIn("Najpierw zwróć uwagę",self.report("Co z tego wynika?")["answer"])
if __name__=="__main__":unittest.main()
