import tempfile,unittest
from pathlib import Path
from agent import Agent,Workspace,Memory
from offline_checks import *
class NoModel:
 def __getattr__(self,k):raise AssertionError("Model should not be used")
TASKS={
"boolean":'Błąd ustawień: tekst false włącza opcję zamiast ją wyłączać, tekst true ma ją włączać. Popraw to, nie zapisuj.',
"counter":'Błąd licznika. Gdy dodaję przedmiot, liczba się zmniejsza. Ma rosnąć o jeden aż do limitu. Znajdź przyczynę i pokaż poprawkę, nic nie zapisuj.',
"coast":'Po puszczeniu gazu auto dalej jedzie. Znajdź przyczynę i pokaż poprawkę.'}
SOURCES={"boolean":"def enabled(value):\n    return bool(value)\n","counter":"def next_count(count, limit):\n    return min(count - 1, limit)\n","coast":"extends RefCounted\n\nfunc step_speed(speed: float, throttle: float, delta: float) -> float:\n    if throttle != 0.0:\n        speed = clampf(speed + throttle * 5.0 * delta, -20.0, 20.0)\n    else:\n        speed = speed # bug, stays same\n    return speed\n"}
class OfflineTests(unittest.TestCase):
 def test_three_distinct(self):
  for kind in TASKS:
   with self.subTest(kind=kind),tempfile.TemporaryDirectory() as d:
    p=Path(d)/("fixture.gd" if kind=="coast" else "fixture.py");p.write_text(SOURCES[kind])
    w=Workspace(d);a=Agent(w,Memory(":memory:"),NoModel(),network=False)
    r=try_offline(a,TASKS[kind]);self.assertIsNotNone(r,kind);self.assertEqual(r[1]["offline_rule"],kind);self.assertEqual(p.read_text(),SOURCES[kind]);self.assertEqual(len(w.pending),1)
 def test_ambiguity_and_unrelated_untouched(self):
  with tempfile.TemporaryDirectory() as d:
   for n in ("one.py","two.py"):(Path(d)/n).write_text(SOURCES["boolean"])
   w=Workspace(d);a=Agent(w,Memory(":memory:"),NoModel(),False)
   self.assertIsNone(try_offline(a,TASKS["boolean"]));self.assertFalse(w.pending)
 def test_reject_complex_and_wrong_type(self):
  self.assertIsNone(candidate("boolean","bool = lambda x: x\n"+SOURCES["boolean"]))
  self.assertIsNone(candidate("boolean","def enabled(value):\n    return str(value)\n"))
  self.assertIsNone(candidate("counter",SOURCES["counter"].replace("count - 1","count - 2")))
  self.assertIsNone(request_kind("Co potrafisz?"))
 def test_source_preservation(self):
  for kind,s in SOURCES.items():
   c=candidate(kind,s);self.assertIsNotNone(c)
   good=replace_line(s,c);self.assertTrue(verify(kind,s,good,c))
   self.assertFalse(verify(kind,s,good+"\n",c))
if __name__=="__main__":unittest.main()
class OfflineChatTests(unittest.TestCase):
 def test_chat_no_engine_and_followup(self):
  import gui
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/"settings.py";p.write_text(SOURCES["boolean"])
   m=Memory(":memory:");s=gui.State(Workspace(root),m,gui.PhotoOnlyModel())
   answer=s.action("chat_send",{"text":TASKS["boolean"]})
   self.assertIn("bez uruchamiania modelu",answer["answer"]);self.assertEqual(len(answer["proposals"]),1)
   self.assertEqual(p.read_text(),SOURCES["boolean"])
   blocked=s.action("chat_send",{"text":TASKS["boolean"]});self.assertIn("Najpierw zapisz",blocked["answer"]);self.assertEqual(len(blocked["proposals"]),1)
   detail=s.action("chat_send",{"text":"Co się zmieniło? Wyjaśnij krótko."})
   self.assertIn("czeka",detail["answer"]);self.assertIn("isinstance",detail["answer"])
   m.db.close()
