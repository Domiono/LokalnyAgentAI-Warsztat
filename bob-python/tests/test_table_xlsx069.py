import tempfile,unittest,base64,json,io
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,table_xlsx069 as x
from table_xlsx_fixture069 import *
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class Xlsx(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  (self.root/"untouched.txt").write_bytes(b"untouched")
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):
  with patch("research.run",side_effect=AssertionError("network")):return self.state.action("chat_send",{"text":q})
 def actual(self,r,body,totals):
  self.assertIn("Przygotowałem edytowalny arkusz XLSX",r["answer"])
  raw=base64.b64decode(r["history"][-1]["table_xlsx069"]);a=self.state.chat.last_anchor()
  self.assertEqual(check(raw,body,totals),a[x.KEY]["sha"]);return raw
 def test_end_to_end_and_historical(self):
  self.send(IMPORT)
  r=self.send(TOTAL);raw1=self.actual(r,TABLE,True);self.assertIn("nie przelicza się sam po edycji",r["answer"])
  r=self.send(SUMMARY);self.assertIn("Suma: 8,25",r["answer"]);self.assertNotIn("table_xlsx069",r["history"][-1])
  r=self.send(PLAIN);raw2=self.actual(r,TABLE,False);self.assertNotEqual(raw1,raw2)
  hist=[base64.b64decode(row["table_xlsx069"]) for row in r["history"] if row.get("table_xlsx069")]
  self.assertEqual(hist,[raw1,raw2])
  self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},{"untouched.txt":b"untouched"})
 def test_precision_text_and_independent_parser(self):
  self.send(IMPORT_PRECISE);r=self.send(TOTAL);raw=self.actual(r,PRECISION,True)
  self.assertIn("2 wartości o ponad 15 cyfrach",r["answer"])
  # The host has an independent OpenXML reader. CI without this optional
  # validation package still runs the independent stdlib XML cell checks.
  try:import openpyxl
  except ImportError:return
  book=openpyxl.load_workbook(io.BytesIO(raw));ws=book.active
  self.assertEqual(list(ws.values),[("Kategoria","Kwota"),("-Kod","123456789012.12345678"),("B",1e-8),("Razem","123456789012.12345679")])
  self.assertEqual(ws.freeze_panes,"A2");self.assertEqual(ws["B2"].data_type,"s");self.assertEqual(ws["B3"].data_type,"n");self.assertEqual(ws["B4"].data_type,"s")
  ws["A2"]="Edytowalne";out=io.BytesIO();book.save(out);self.assertEqual(openpyxl.load_workbook(io.BytesIO(out.getvalue())).active["A2"].value,"Edytowalne")
 def test_mixed_total_hold_and_reset(self):
  self.assertEqual(self.send(TOTAL)["answer"],x.HOLD)
  self.send(IMPORT);self.assertEqual(self.send(MIXED)["answer"],x.HOLD)
  self.send(IMPORT_AGG);self.assertEqual(self.send(TOTAL)["answer"],x.TOTAL_HOLD)
  self.actual(self.send(PLAIN),AGG,False)
  self.send("Zmień temat");self.assertFalse(any("table_xlsx069" in row for row in self.state.chat.history()))
 def test_tamper_and_new_table(self):
  self.send(IMPORT);r=self.send(TOTAL);a=self.state.chat.last_anchor();self.actual(r,TABLE,True)
  malicious=json.loads(json.dumps(a));malicious[x.KEY]["totals"]=False;raw,count=workbook(table(TABLE),False);malicious[x.KEY]["sha"]=sha(raw);malicious[x.KEY]["precision_text"]=count
  self.assertIsNone(x.captured(self.state.chat,malicious))
  self.send(IMPORT_PRECISE);self.actual(self.send(TOTAL),PRECISION,True)
  another=self.state.chat.last_anchor();another[x.KEY]["request_sha"]=a[x.KEY]["request_sha"]
  # Same natural request can legitimately exist for multiple actual tables,
  # but another digest with no matching source/request proof must be held.
  another["digest065"]="f"*64;self.assertIsNone(x.captured(self.state.chat,another))
 def test_no_formula_and_strict_numeric(self):
  with self.assertRaises(ValueError):table("Kategoria;Kwota | A;=2+2")
  self.assertIsNone(x.request("Zapisz tabelę nr 1 jako CSV"))
  self.assertEqual(x.request("Zrób z tych danych arkusz kalkulacyjny"),"plain")
  self.assertEqual(x.request("Zapisz tabelę jako arkusz Excela"),"plain")
if __name__=="__main__":unittest.main()
