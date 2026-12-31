import unittest,tempfile
from unittest.mock import patch
from current_research_fixture066 import *
import current_research066 as c, research,web_search
class Current066(unittest.TestCase):
 def test_heldout_and_guards(self):
  examples=[(Q,QUERY),(Q2,QUERY2),("Czy nadal obowiązuje ustawa Alfa?","ustawa alfa obowiazuje"),("Jak obecnie wygląda sytuacja komunikacyjna Krakowa?","sytuacja komunikacyjna krakowa"),("Co nowego w programie Gamma?","programie gamma"),("Jak wygląda dzisiaj ruch drogowy Warszawy?","ruch drogowy warszawy")]
  for q,want in examples:self.assertIsNone(research.query(q),q);self.assertEqual(c.request(q),want,q)
  for q in ["Co to jest fotosynteza?","Co nowego?","Co nowego w moim projekcie?","Co się teraz dzieje w moim pliku?","Czy nadal działa mój skrypt?","Napisz bajkę o tym co teraz dzieje się w porcie","Czy wciąż działa ta funkcja?","Jak wygląda obecnie example.com?","Czy nadal działa moje konto?","Czy nie działa program Orlik?","Co nowego w private@example.com?"]:
   self.assertIsNone(c.request(q),q)
 def test_actual_state_current_and_dates(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");state=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"]);self.assertEqual(result["history"][-1]["sources"],URLS[:2]);self.assertIn("2020-05-01 (deklaracja strony)",result["answer"]);self.assertIn("brak deklaracji",result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"]);self.assertIn("Nie potwierdzam, że znalezione informacje są najnowsze",result["answer"])
    result=state.action("chat_send",{"text":Q2});self.assertEqual(result["history"][-1]["sources"],URLS[2:]);self.assertIn(BODY[2],result["answer"])
    self.assertEqual([x.args[0] for x in s.call_args_list],[SEARCH,SEARCH2]);self.assertEqual([x.args[0] for x in r.call_args_list],URLS)
   mem.db.close()
 def test_actual_no_search_for_private_creative_local(self):
  import gui,json
  from pathlib import Path
  from agent import Workspace,Memory
  class Model:
   def complete(self,*args):return {"content":json.dumps({"name":"final","arguments":{"text":"To jest lokalna przykładowa odpowiedź."}})}
  with tempfile.TemporaryDirectory() as td:
   (Path(td)/"main.py").write_text("print(1)")
   mem=Memory(":memory:");state=gui.State(Workspace(td),mem,Model())
   with patch.object(web_search,"search",side_effect=AssertionError("unexpected external search")) as s,patch.object(public_web,"read_url",side_effect=AssertionError("unexpected read")) as r:
    for q in ("Co nowego w moim projekcie?","Czy nadal działa mój skrypt?","Napisz krótką bajkę o porcie","Pokaż plik main.py"):state.action("chat_send",{"text":q})
    s.assert_not_called();r.assert_not_called()
   mem.db.close()
 def test_failure_no_false_current_claim(self):
  with patch.object(web_search,"search",side_effect=ValueError("blocked")),patch.object(public_web,"read_url") as r:
   answer,a=c.run(Q,QUERY);self.assertIn("Nie potwierdziłem aktualnych informacji",answer);self.assertNotIn("Sprawdziłem publiczne wyniki",answer);self.assertEqual(a["sources"],[]);r.assert_not_called()
