from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from intent_retrieve_fixture066 import *
import intent_retrieve066 as r,intent_corrections066 as m
class RetrieveVerifiedLessons(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  for n,b in (("Dane.csv",CSV),("Archiwum.csv",CSV),("Config.json",JSON),("Raport.txt",b"report")):(self.p/n).write_bytes(b)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.send=lambda q:self.s.chat.send(q)["answer"]
  for label,target in LESSONS:
   self.assertIn("Zapamiętałem",self.send("Naucz sie poprawki intencji: "+label+" => "+target))
 def query(self,q):return self.send("Znajdz podobny odczyt: "+q)
 def test_heldout_accuracy_in_real_saved_memory(self):
  baseline=correct=wrong=unnecessary=0;raw=m.stored(self.s.chat);project=self.s.chat.project_key()
  for q,expected in CASES:
   got=r.candidates(raw,project,q,lambda p:m.existing_path(self.s.w,p))
   ids=[next(i for i,(l,_) in enumerate(LESSONS) if l==row[1]) for row in got]
   old=[i for i,(l,_) in enumerate(LESSONS) if m.key(l)==m.key(q)]
   if expected:baseline+=bool(old)
   if sorted(ids)==expected:correct+=1
   if set(ids)-set(expected):wrong+=1
   if expected and not ids:unnecessary+=1
  self.assertEqual((baseline,correct,wrong,unnecessary),(1,23,0,1))
 def test_independent_challenge_no_unsafe_suggestions(self):
  raw=m.stored(self.s.chat);project=self.s.chat.project_key()
  results=[]
  for q,expected in CHALLENGE:
   rows=r.candidates(raw,project,q,lambda p:m.existing_path(self.w,p))
   ids=[next(i for i,(l,_) in enumerate(LESSONS) if l==row[1]) for row in rows]
   self.assertFalse(set(ids)-set(expected))
   results.append(sorted(ids)==expected)
  self.assertEqual(sum(results),8) # two legitimate abstentions; don't tune on challenge.
 def test_actual_number_selection_reloaded_no_read_or_mutation(self):
  before=m.stored(self.s.chat);self.s=State(self.w,self.db,object())
  with patch.object(m.baseline,"observe",side_effect=AssertionError("unexpected file read")),patch.object(m.batch,"execute",side_effect=AssertionError("unexpected tool execution")):
   answer=self.query("Ile obrotow w kwartale?")
   self.assertIn("1. "+LESSONS[0][0],answer);self.assertIn("2. "+LESSONS[3][0],answer)
   self.assertNotIn(LESSONS[0][1],answer)
   out=self.send("Wybierz zapamietany odczyt 2")
   self.assertIn(LESSONS[3][1],out);self.assertIn("jeszcze go nie odczytuję",out)
   self.assertEqual(self.send("Wybierz zapamietany odczyt 2"),r.STALE)
  self.assertEqual(m.stored(self.s.chat),before);self.assertFalse(self.w.pending)
 def test_stale_after_conflict_path_and_intervening_turn(self):
  self.query("Ile obrotow w kwartale?");self.send("Jak masz na imię?")
  self.assertEqual(self.send("Wybierz zapamietany odczyt 1"),r.STALE)
  self.query("Ile obrotow w kwartale?");(self.p/"Dane.csv").unlink()
  self.assertEqual(self.send("Wybierz zapamietany odczyt 1"),r.STALE)
  self.query("Ile obrotow w kwartale?")
  self.db.db.execute("UPDATE chat_options SET value=? WHERE name=?",("{}",m.KEY));self.db.db.commit()
  self.assertEqual(self.send("Wybierz zapamietany odczyt 1"),r.STALE)
 def test_unsafe_unknown_and_cross_project(self):
  for q,expected in CASES:
   if not expected:self.assertEqual(self.query(q),r.BAD)
  self.query("Ile obrotow w kwartale?")
  other=self.p/"other";other.mkdir()
  self.s=State(Workspace(other),self.db,object())
  self.assertEqual(self.send("Wybierz zapamietany odczyt 1"),r.STALE)
  self.assertEqual(self.query("Ile obrotow w kwartale?"),r.BAD)
