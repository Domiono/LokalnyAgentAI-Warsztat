import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,draft_print069 as d
from draft_print_fixture069 import *
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class Print(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  (self.root/"untouched.txt").write_bytes(b"untouched")
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):
  with patch("research.run",side_effect=AssertionError("network")):return self.state.action("chat_send",{"text":q})
 def prepare(self):
  for q,e in PRE:self.assertEqual(self.send(q)["answer"],e)
 def test_print_exact_and_edit_followup(self):
  self.prepare();r=self.send(PRINT);self.assertIn("Przygotowałem dokument HTML",r["answer"])
  a=self.state.chat.last_anchor();self.assertEqual(a[d.KEY]["title"],TITLE)
  check(r["history"][-1]["draft_print_html069"].encode(),FULL,TITLE)
  self.assertEqual(self.send(CHANGE)["answer"],REVISED)
  r=self.send(PRINT2);check(r["history"][-1]["draft_print_html069"].encode(),REVISED,"")
  old=[row["draft_print_html069"] for row in r["history"] if row.get("draft_print_html069")]
  self.assertEqual(len(old),2);check(old[0].encode(),FULL,TITLE)
  self.assertEqual(self.send("Cofnij zmianę tekstu")["answer"],FULL)
  self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},{"untouched.txt":b"untouched"})
 def test_false_authority_and_reset(self):
  self.assertEqual(self.send(PRINT)["answer"],d.HOLD)
  self.prepare();self.assertEqual(self.send(MIXED)["answer"],d.HOLD)
  r=self.send(PRINT);a=self.state.chat.last_anchor();self.assertIsNotNone(d.captured(self.state.chat,a))
  a=json.loads(json.dumps(a));a[d.KEY]["title"]="Inny"
  a[d.KEY]["html_sha"]=digest(render(FULL,"Inny"))
  self.assertIsNone(d.captured(self.state.chat,a))
  self.send("Zmień temat");self.assertFalse(any("draft_print_html069" in row for row in self.state.chat.history()))
 def test_cross_draft_marker_tamper(self):
  self.prepare();r=self.send(PRINT);a=self.state.chat.last_anchor()
  self.send("Tekst do redakcji: Inny tekst")
  b=self.state.chat.last_anchor()
  a.update(draft_digest065=b["draft_digest065"],draft_version065=b["draft_version065"])
  a[d.KEY]["html_sha"]=digest(render("Inny tekst",TITLE))
  self.assertIsNone(d.captured(self.state.chat,a))
 def test_exact_quote_and_no_mixed(self):
  self.assertEqual(d.request(PRINT),TITLE)
  self.assertIs(d.request(MIXED),False)
  self.assertIs(d.request('Przygotuj ten tekst do druku z tytułem "A" i wyślij'),False)
  self.assertIsNone(d.request("Przygotuj dokument z tych wyników do druku"))
  self.assertIn("A  &amp; B",render("X","A  & B"))
if __name__=="__main__":unittest.main()
