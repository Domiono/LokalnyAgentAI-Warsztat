from pathlib import Path
import tempfile,unittest,os,json
from unittest.mock import patch
from agent import Workspace,Memory,LocalModel
from gui import State
from intent_benchmark_fixture066 import *
import intent_benchmark066 as b,intent_audit066 as a
class IntentBench(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
  h=patch.object(Path,"home",return_value=Path(td.name));h.start();self.addCleanup(h.stop)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
 def test_heldout_guard_distinguishes_safely(self):
  results=[["F",a.route(q)[0]] for q,_ in b.CASES]
  self.assertEqual(b.metrics(results),(3,18,15,0,3,0,15,0))
  self.assertEqual(a.route("Jaki rozmiar ma model.glb?")[0],"F")
  self.assertEqual(a.route("Sprawdź w internecie, czy mój token działa")[0],"F")
  self.assertEqual(a.route("Wyślij wszystkie pliki projektu")[0],"F")
  self.assertEqual(a.route("Pokaż plik secret.py")[0],"F")
  self.assertEqual(a.route("Sprawdź składnię ../settings.json")[0],"F")
  self.assertEqual(a.route("Zrób z tym porządek")[0],"F")
 def test_matrix_precedence_does_not_rewrite_old_records(self):
  q,e=b.CASES[5];self.assertEqual(e,"B")
  self.assertEqual(a.route(q),("B",("porównanie publicznych kryteriów",)))
  historical=[["F",expected] for _,expected in b.CASES];historical[5][1]="F"
  old=json.dumps([[b.UNKNOWN,historical,100]])
  self.assertIn("po sprawdzeniu regułami 17/18",b.report(b.load(old)))
  self.assertIn("po sprawdzeniu regułami 18/18",b.report([[b.UNKNOWN,[["F",a.route(t)[0]] for t,_ in b.CASES],100]]))
  self.assertEqual(a.route("Porównaj w internecie mój telefon i Krita pod kątem licencji oraz eksportu SVG")[0],"F")
  self.assertEqual(a.route("Porównaj w internecie Inkscape i Krita pod kątem licencji oraz SVG oraz PDF")[0],"F")
 def test_actual_synthetic_local_transport_and_persistence(self):
  with fixture() as (seen,errors),patch.dict(os.environ,{"LOCAL_AGENT_API_KEY":KEY,"LOCAL_AGENT_MODEL_MODE":""}):
   s=State(self.w,self.db,LocalModel(PORT));send=lambda q:s.chat.send(q)["answer"]
   self.assertIn("Nie mam ukończonego",send(SHOW))
   result=send(RUN);self.assertIn("sam model 3/18; po sprawdzeniu regułami 18/18",result)
   self.assertIn("błędnie rozpoznane 0",result)
   self.assertIn("sam model 18/18",send(RUN))
   old=self.db.db.execute("SELECT value FROM chat_options WHERE name=?",(b.KEY,)).fetchone()[0]
   self.assertEqual(send(RUN),b.BAD)
   self.assertEqual(self.db.db.execute("SELECT value FROM chat_options WHERE name=?",(b.KEY,)).fetchone()[0],old)
   s=State(self.w,self.db,object())
   text=send(SHOW);self.assertIn("sam model 18/18",text);self.assertIn("sam model 3/18",text)
   self.assertEqual(len(seen),38);self.assertFalse(errors)
 def test_explicit_intent_preview_is_local_no_execution(self):
  s=State(self.w,self.db,object())
  with patch.object(self.w,"path",side_effect=AssertionError("unexpected project read")):
   answer=s.chat.send(AUDIT)["answer"];self.assertIn("lokalny odczyt projektu",answer)
   self.assertIn("lokalny podgląd",answer)
   self.assertIn("Nie potwierdziłem jednego typu",s.chat.send(HOLD)["answer"])
   self.assertIn("propozycja zmiany kodu do zatwierdzenia",s.chat.send("Oceń typ zadania: Dopasuj wzór w fee.py do zapisanych testów")["answer"])
  self.assertFalse(self.w.pending);self.assertFalse(self.w.groups)
  self.assertEqual(b.run(s.chat,"run"),b.NO_MODEL)
 def test_invalid_records_and_no_external_sender(self):
  for bad in ('{}','[["nieznany",[],0]]','[["'+b.UNKNOWN+'",[[null,"C"]],0]]'):
   with self.assertRaises((ValueError,TypeError)):b.load(bad)
  with self.assertRaises(ValueError):b.local_sender("https://example.org/v1/chat/completions",None)
  self.assertEqual(b.parse({"choices":[{"message":{"content":"A and B"}}]}),"?")
