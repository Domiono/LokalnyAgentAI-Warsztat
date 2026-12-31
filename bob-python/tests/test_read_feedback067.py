from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from intent_retrieve_fixture066 import LESSONS,CSV,JSON
import intent_retrieve066 as r,intent_corrections066 as m,read_feedback067 as f
Q="Znajdz podobny odczyt: Ile obrotow w kwartale?"
SEL=lambda i:"Wybierz zapamietany odczyt "+str(i)
YES="Ten zapamietany odczyt byl trafny";NO="Odrzuc te zapamietana propozycje"
CLEAR="Usun wybory zapamietanych odczytow";LIST="Pokaz wybory zapamietanych odczytow"
class ReadFeedback(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  for n,b in (("Dane.csv",CSV),("Archiwum.csv",CSV),("Config.json",JSON),("Raport.txt",b"report")):(self.p/n).write_bytes(b)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
  for label,target in LESSONS:self.assertIn("Zapamiętałem",self.chat("Naucz sie poprawki intencji: "+label+" => "+target))
 def test_actual_accepted_read_changes_rank_and_explicit_rejection(self):
  self.assertIn("1. "+LESSONS[0][0],self.chat(Q))
  self.assertIn(LESSONS[3][1],self.chat(SEL(2)))
  self.assertIn("Suma: 12",self.chat(LESSONS[3][1]))
  self.assertIn("Zapamiętałem trafny wybór",self.chat(YES))
  raw=f.stored(self.s.chat);self.assertNotIn("Suma:",raw);self.assertNotIn(LESSONS[3][0],raw)
  self.s=State(self.w,self.db,object())
  with patch.object(m.baseline,"observe",side_effect=AssertionError("ranking or choice read file")):
   reordered=self.chat(Q);self.assertIn("1. "+LESSONS[3][0],reordered);self.assertIn("wcześniej potwierdzony wybór",reordered)
   self.assertIn(LESSONS[0][1],self.chat(SEL(2)))
   self.assertIn("Zapamiętałem odrzucenie",self.chat(NO))
   revised=self.chat(Q);self.assertIn("Pominąłem 1",revised);self.assertIn("1. "+LESSONS[3][0],revised);self.assertNotIn("2. "+LESSONS[0][0],revised)
  self.assertIn("trafne 1, odrzucone 1",self.chat(LIST));self.assertIn("Usunąłem wybory",self.chat(CLEAR))
  self.assertIn("1. "+LESSONS[0][0],self.chat(Q))
 def test_positive_requires_exact_immediate_complete_and_current_result(self):
  self.chat(Q);self.chat(SEL(2));self.assertEqual(self.chat(YES),f.BAD)
  self.chat(Q);self.chat(SEL(2));self.chat(LESSONS[0][1]);self.assertEqual(self.chat(YES),f.BAD)
  self.chat(Q);self.chat(SEL(2));self.chat(LESSONS[3][1]);(self.p/"Archiwum.csv").write_bytes(b"Nazwa;Cena\nA;999\n")
  self.assertEqual(self.chat(YES),f.STALE);self.assertEqual(f.stored(self.s.chat),"{}")
  self.chat(Q);self.chat(SEL(2));self.chat(LESSONS[3][1]);self.chat("Jak masz na imię?")
  self.assertEqual(self.chat(YES),f.BAD)
 def test_all_rejections_are_explicit_and_never_fallback(self):
  self.chat(Q);self.chat(SEL(1));self.assertIn("Zapamiętałem odrzucenie",self.chat(NO))
  result=self.chat(Q);self.assertIn("1. "+LESSONS[3][0],result);self.assertIn("Pominąłem 1",result)
  self.chat(SEL(1));self.assertIn("Zapamiętałem odrzucenie",self.chat(NO))
  self.assertIn("odrzuciłeś wszystkie pasujące propozycje",self.chat(Q))
  self.assertEqual(self.chat(SEL(1)),r.STALE)
  self.assertIn("Usunąłem wybory",self.chat(CLEAR))
  self.assertIn("1. "+LESSONS[0][0],self.chat(Q))
 def test_expiry_unrelated_context_project_and_changed_definition(self):
  self.chat(Q);self.chat(SEL(2));self.chat(LESSONS[3][1]);self.chat(YES)
  raw=f.stored(self.s.chat);row=next(iter(f.load(raw).values()))
  old=m.stored(self.s.chat);project=self.s.chat.project_key()
  expires,anchor=r.search(old,project,"Ile obrotow w kwartale?",lambda p:m.existing_path(self.w,p),raw,clock=lambda:row[4]+f.TTL)
  self.assertIn("1. "+LESSONS[0][0],expires)
  unrelated=self.chat("Znajdz podobny odczyt: Sprawdz obroty kwartalu archiwum")
  self.assertNotIn("wcześniej potwierdzony wybór",unrelated)
  self.chat("Usun poprawke intencji: "+LESSONS[3][0])
  self.chat("Naucz sie poprawki intencji: "+LESSONS[3][0]+" => "+LESSONS[0][1])
  self.assertNotIn("wcześniej potwierdzony wybór",self.chat(Q))
  other=self.p/"other";other.mkdir();self.s=State(Workspace(other),self.db,object())
  self.assertIn("trafne 0, odrzucone 0",self.chat(LIST))
