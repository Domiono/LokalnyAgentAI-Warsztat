from pathlib import Path
import tempfile,unittest,json
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from research_claim_fixture065 import Q,URLS,search,read,EXPECTED
import source_memory067 as m,public_web
class SourceMemory(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def research(self):
  with patch("web_search.search",side_effect=search),patch("public_web.read_url",side_effect=read):
   self.assertIn(EXPECTED,self.chat(Q))
  return self.s.chat.last_anchor()
 def save(self,name="Alfa",days=7):
  self.research();result=self.chat("Zapamietaj zrodlo S1 jako "+name+" na "+str(days)+" dni")
  self.assertIn("Zapamiętałem publiczne źródło",result)
 def test_real_source_bookmark_after_chat_clear_reload_and_expiry(self):
  self.save(days=1);raw=m.stored(self.s.chat);entry=m.load(raw)["alfa"]
  self.assertEqual(entry[1],URLS[0]);self.assertEqual(entry[4],1)
  self.assertEqual(len(entry[5]),1);self.assertNotIn("UNVERIFIED_SNIPPET",raw)
  self.s.chat.clear();self.s=State(self.w,self.db,object())
  with patch("public_web.read_url",side_effect=AssertionError("offline recall must not fetch")):
   answer=self.chat("Pokaz zapamietane zrodlo Alfa")
   self.assertIn(URLS[0],answer);self.assertIn("To zapis historyczny",answer)
   result=m.handle(self.s.chat,("show","Alfa",None,None),None,clock=lambda:entry[3]+m.DAY)
   self.assertIn("termin sprawdzenia upłynął",result)
   self.assertIn("Alfa",self.chat("Pokaz zapamietane zrodla"))
  self.assertEqual(m.stored(self.s.chat),raw)
 def test_real_explicit_reread_exact_changed_and_unavailable(self):
  self.save();initial=m.stored(self.s.chat);entry=m.load(initial)["alfa"]
  with patch("public_web.read_url",side_effect=read) as reader:
   outcome=m.handle(self.s.chat,("refresh","Alfa",None,None),None,clock=lambda:entry[3]+12345)
   self.assertIn("Ponownie odnalazłem 1/1",outcome);reader.assert_called_once_with(URLS[0])
  raw=m.stored(self.s.chat);self.assertGreater(m.load(raw)["alfa"][3],entry[3])
  changed=public_web.extract(b"<p>Alfa no longer contains the old evidence passage.</p>",URLS[0])
  with patch("public_web.read_url",return_value=changed):
   self.assertIn("odnaleziono 0/1",self.chat("Odswiez zapamietane zrodlo Alfa"))
  self.assertEqual(m.stored(self.s.chat),raw)
  with patch("public_web.read_url",side_effect=OSError("offline")):
   self.assertEqual(self.chat("Odswiez zapamietane zrodlo Alfa"),m.FAILED)
  self.assertEqual(m.stored(self.s.chat),raw)
  self.assertIn("Usunąłem",self.chat("Usun zapamietane zrodlo Alfa"))
  self.assertEqual(self.chat("Pokaz zapamietane zrodlo Alfa"),m.MISSING)
 def test_unverified_source_private_label_collision_replacement(self):
  self.assertEqual(self.chat("Zapamietaj zrodlo S1 jako Alfa"),m.BAD)
  self.save();before=m.stored(self.s.chat)
  a=self.research();self.assertEqual(self.chat("Zapamietaj zrodlo S9 jako Nowy"),m.BAD)
  self.research();self.assertEqual(self.chat("Zapamietaj zrodlo S1 jako token"),m.BAD)
  self.research();self.assertIn("Taka nazwa",self.chat("Zapamietaj zrodlo S2 jako Alfa"))
  self.assertEqual(m.stored(self.s.chat),before)
  self.research();self.assertIn("Zapamiętałem",self.chat("Zastap zrodlo S2 jako Alfa na 30 dni"))
  self.assertEqual(m.load(m.stored(self.s.chat))["alfa"][1],URLS[1])
 def test_only_cited_body_no_snippet_and_clock_rollback(self):
  anchor=self.research()
  anchor["read_sources"][0].pop("citation_indexes",None)
  self.assertEqual(m.handle(self.s.chat,("save","Alfa",1,7),anchor),m.BAD)
  self.save();row=m.load(m.stored(self.s.chat))["alfa"]
  self.assertIn("zegar urządzenia cofnięty",m.describe(row,row[3]-1))
