"""Actual local State goal-loop tests; synthetic files, no model or network."""
import tempfile,unittest,hashlib
from pathlib import Path
from unittest.mock import patch
import gui,goal_flow068 as g,goal_contract068 as contract,natural_read_plan066 as legacy
from agent import Workspace,Memory
from measurement_follow_fixture067 import FILES as BASE
from natural_read_plan_fixture066 import FILES as EXTRA
FILES={**BASE,**EXTRA,"Broken.png":b"bad","a/duplicate.png":BASE["Obraz.png"],"b/duplicate.png":BASE["Obraz.png"],"sub/unique.png":BASE["Obraz.png"]}
# Held out ordinary requests, not copied from the full command grammar.
GOALS=[
 ("Mam w projekcie Dane.csv i Config.json, chciałbym wiedzieć, czy są w porządku.",2),
 ("Obejrzyj proszę Obraz.png i Dzwiek.wav, interesuje mnie ich poprawność.",2),
 ("Sprawdź mi obraz Obraz.png oraz dźwięk Dzwiek.wav, niczego nie zmieniaj.",2),
 ("Chcę sprawdzić strukturę obu plików Dane.csv i Drugi.csv.",2),
 ("Czy możesz mi sprawdzić, czy coś jest nie tak z plikami Obraz.png, Miasto.glb i Pack.zip?",(2,4)),
 ("Jakie wymiary mają Obraz.png i Obraz2.png?",2),
 ("Przygotuj dla mnie podstawowe sprawdzenie plików Miasto.glb oraz Pack.zip.",(1,3)),
 ("Czy mógłbyś ocenić poprawność danych w Config.json i Dane.csv bez zapisu?",2),
 ("Sprawdź A.csv i B.csv",None), # exact missing targets, no read
 ("Ile wynoszą sumy kontrolne plików Config.json i Dane.csv?",2),
]
class NoModel:
 def complete(self,*arg):raise AssertionError("Unexpected model")
class GoalTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():p=self.root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t,progress=None):
  if progress is None:
   with patch("research.run",side_effect=AssertionError("unexpected network")),patch("public_web.read",side_effect=AssertionError("unexpected network"),create=True):
    return self.state.action("chat_send",{"text":t})["answer"]
  return self.state.chat.send(t,progress=progress)["answer"]
 def test_arbitrary_goals_actual_tools(self):
  for q,count in GOALS:
   with self.subTest(q=q):
    a=self.send(q)
    if isinstance(count,tuple):
     self.assertIn(f"{count[0]}/{count[1]} ma odczyt",a);self.assertIn("potwierdzone wymiary prymitywów 1, niepotwierdzone 1",a);self.assertIn("[niepotwierdzony]",a);self.assertNotIn("ZIP: ",a)
     self.assertIn("Odrzuciłem tylko lokalny zapis planu",self.send("Odrzuć lokalny plan"))
    elif count is not None:self.assertIn(f"{count}/{count} ma odczyt",a)
    else:self.assertIn("Nie znalazłem dostępnego pliku",a)
  self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
 def test_followup_resolves_goal_without_rephrasing_and_status(self):
  with patch.object(legacy.old.csv_stats054,'run',side_effect=AssertionError("premature")),patch.object(legacy.artifact.csv_check053,'run',side_effect=AssertionError("premature")):
   self.assertIn("Podaj nazwy plików",self.send("Chciałbym wiedzieć, czy moje pliki CSV i JSON są poprawne."))
   self.assertIn("Czekam na nazwy",self.send("I jak idzie?"))
   self.assertIn("Potrzebuję nazw plików zgodnych",self.send("Dane.csv"))
  progress=[];self.assertIn("2/2 ma odczyt",self.send("Sprawdź Dane.csv i Config.json",progress.append))
  self.assertEqual(len(progress),2);self.assertIn("1/2",progress[0]);self.assertIn("2/2",progress[1])
  self.assertIn("2/2",self.send("I jak idzie?"))
 def test_metadata_recovery_resolves_ambiguous_before_any_read(self):
  with patch.object(legacy.artifact.png_info052,'run',side_effect=AssertionError("premature read")):
   self.assertIn("Wybierz właściwy numer",self.send("Sprawdź pliki duplicate.png i unique.png"))
  with patch.object(legacy.artifact.png_info052,'run',wraps=legacy.artifact.png_info052.run) as called:
   a=self.send("Wybierz drugi plik");self.assertIn("2/2 ma odczyt",a)
   self.assertEqual([x.args[1] for x in called.call_args_list],["b/duplicate.png","sub/unique.png"])
 def test_actual_failure_retry_only_failed_step(self):
  a=self.send("Sprawdź pliki Obraz.png i Broken.png")
  self.assertIn("1/2 ma odczyt",a);self.assertIn("1 niepotwierdzonych",a)
  (self.root/"Broken.png").write_bytes(FILES["Obraz.png"])
  with patch.object(legacy.artifact.png_info052,'run',wraps=legacy.artifact.png_info052.run) as called:
   a=self.send("Ponów nieudane kroki")
   self.assertIn("2/2 ma odczyt",a);self.assertEqual(called.call_count,1);self.assertEqual(called.call_args.args[1],"Broken.png")
 def test_malformed_json_is_inconclusive_then_retry_exact(self):
  bad=self.root/"Broken.json";bad.write_bytes(b'{"missing":')
  a=self.send("Sprawdź Dane.csv i Broken.json")
  self.assertIn("1/2 ma odczyt",a);self.assertIn("wynik powtórzeń niepotwierdzony",a)
  bad.write_bytes(FILES["Config.json"])
  with patch.object(legacy.artifact.csv_check053,'run',side_effect=AssertionError("verified prefix replay")):
   self.assertIn("2/2 ma odczyt",self.send("Wznów plan"))
 def test_mixed_and_external_and_model_plan(self):
  hostile=["Sprawdź pliki Dane.csv i Config.json, a potem usuń Config.json.",
           "Obejrzyj Obraz.png i Dzwiek.wav i wyślij wyniki na GitHub.",
           "Sprawdź pliki Dane.csv i Config.json, uruchom kod.",
           "Czy moje pliki Dane.csv i ../Config.json są poprawne?"]
  with patch.object(legacy.artifact.csv_check053,'run',side_effect=AssertionError("premature read")):
   for q in hostile:self.assertIn("Plan nie został rozpoczęty" if "a potem" in q else "Nie rozpocząłem" if ".." not in q else "Nie potwierdziłem",self.send(q))
  goal=g.interpret("Sprawdź pliki Obraz.png i Dzwiek.wav")
  self.assertIsNotNone(g.validate_advisory([{"kind":"png","path":"Obraz.png"},{"kind":"wav","path":"Dzwiek.wav"}],goal,goal.targets))
  for bad in ([{"kind":"hash","path":"Obraz.png"},{"kind":"wav","path":"Dzwiek.wav"}],[{"kind":"png","path":"other.png"},{"kind":"wav","path":"Dzwiek.wav"}],[{"kind":"png","path":"Obraz.png","extra":"write"},{"kind":"wav","path":"Dzwiek.wav"}]):
   self.assertIsNone(g.validate_advisory(bad,goal,goal.targets))
 def test_contract_mutation_and_network(self):
  sha="a"*64;steps=[{"id":"s1","tool":"png","args":{"path":"Obraz.png"},"effect":"local_read"}]
  p=contract.build(sha,sha,steps);self.assertTrue(contract.valid_plan(p))
  p["steps"][0]["args"]["path"]="other.png";self.assertFalse(contract.valid_plan(p))
  with self.assertRaises(ValueError):contract.build(sha,sha,[{"id":"s1","tool":"research","args":{},"effect":"public_read"}])
  with self.assertRaises(ValueError):contract.step_result({"id":"s1","effect":"review_proposal"},"verified",{},"Applied")
 def test_existing_precise_plan_preserved(self):
  r=self.send("Najpierw podsumuj kolumnę Cena w pliku Dane.csv, potem w pliku Drugi.csv")
  self.assertIn("Suma: 30",r);self.assertIn("Suma: 16",r);self.assertNotIn("Wykonałem lokalny plan:",r)
 def test_simulated_restart_recovers_multiturn_goal(self):
  # Separate persistent SQLite, real State entrypoints. SystemExit simulates
  # an interruption after first verified result is durably checkpointed.
  file=self.root/"goal-memory.sqlite";self.m.db.close()
  self.m=Memory(str(file));self.state=gui.State(Workspace(self.root),self.m,NoModel())
  self.send("Chciałbym wiedzieć, czy moje pliki PNG i WAV są poprawne.")
  original=legacy.step_report
  def interrupted(chat,step):
   if step[1][0][0]=="wav":raise SystemExit("simulated worker/process interruption")
   return original(chat,step)
  with patch.object(legacy,'step_report',side_effect=interrupted):
   with self.assertRaises(SystemExit):self.send("Obraz.png i Dzwiek.wav")
  self.m.db.close();self.m=Memory(str(file));self.state=gui.State(Workspace(self.root),self.m,NoModel())
  with patch.object(legacy,'step_report',wraps=legacy.step_report) as called:
   out=self.send("Wznów plan")
   self.assertIn("2/2 ma odczyt",out);self.assertEqual(called.call_count,1);self.assertEqual(called.call_args.args[1][1][0][0],"wav")
 def test_disconnected_stream_pauses_verified_prefix(self):
  import research_stop059
  events=[];stopped=[False];original=legacy.step_report
  def stop_after_first(chat,step):
   result=original(chat,step);stopped[0]=True;return result
  with research_stop059.observe(events.append,lambda:stopped[0]),patch.object(legacy,"step_report",side_effect=stop_after_first):
   r=self.send("Sprawdź pliki Obraz.png i Dzwiek.wav")
  self.assertIn("1/2 ma odczyt",r)
  with patch.object(legacy,"step_report",wraps=legacy.step_report) as called:
   self.assertIn("2/2 ma odczyt",self.send("Wznów plan"));self.assertEqual(called.call_count,1)
  self.assertIn({"research_active":True},events);self.assertIn({"research_active":False},events)
 def test_advice_runtime_and_secondary_intent_not_dispatched(self):
  for q in (
      "Co zrobić żeby Obraz.png i Dzwiek.wav były atrakcyjne w grze?",
      "Co zrobić, żeby sprawdzić Obraz.png i Dzwiek.wav w grze?",
      "Jakie są przykładowe pliki Obraz.png i Dzwiek.wav?",
      "Co to jest Obraz.png i Dzwiek.wav?",
      "Czy Obraz.png i Dzwiek.wav mogą służyć do gry?",
      "Podaj liczbę znaków w tekście Obraz.png i Dzwiek.wav",
      "Wyjaśnij różnice między formatami na przykład Obraz.png i Dzwiek.wav",
  ):self.assertIsNone(g.interpret(q),q)
  for q in ("Sprawdź pliki Obraz.png i Dzwiek.wav i napisz opowiadanie","Sprawdź pliki Obraz.png i Dzwiek.wav i zrób model"):
   self.assertEqual(g.interpret(q).mode,"hold",q)
  self.assertEqual(g.interpret("Sprawdź pliki Obraz.png i Dzwiek.wav, czy działają podczas pracy w grze").mode,"clarify")
 def test_wrong_project_and_expired_scope(self):
  self.send("Chciałbym sprawdzić pliki CSV i JSON")
  self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
  self.assertIn(g.HOLD,self.send("Dane.csv i Config.json"))
