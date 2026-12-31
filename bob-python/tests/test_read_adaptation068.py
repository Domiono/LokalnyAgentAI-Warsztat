"""Actual State feedback adaptation, privacy/legacy/negative proof."""
import tempfile,json,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,read_feedback067 as f,intent_corrections066 as lessons,intent_retrieve066 as r,goal_flow068 as g
from test_goal_flow068 import NoModel
from read_adaptation_fixture068 import *
class AdaptationTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.tmp.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})["answer"]
 def test_actual_native_fixture_all_turns(self):
  learned=None
  for i,(q,e,_) in enumerate(STEPS):
   with self.subTest(i=i):
    if i==15:self.state=gui.State(Workspace(self.root),self.m,NoModel())
    if q.startswith(SEARCH) or q.startswith(SEL):
     with patch.object(lessons.baseline,"observe",side_effect=AssertionError("recommendation read content")):a=self.send(q)
    else:a=self.send(q)
    self.assertIn(e,a)
    self.assertEqual(self.state.chat.db.execute("SELECT content FROM chat_messages WHERE role='user' ORDER BY id DESC LIMIT 1").fetchone()[0],STEPS[i][2])
    self.assertNotIn("sugeruję na podstawie podobnych",a)
    if i in (12,15,17):self.assertIn("1. "+NORTH,a);self.assertIn("2. "+SOUTH,a)
    if i==14:
     learned=f.stored(self.state.chat);rows=f.load(learned)
     self.assertEqual(len(rows),3);self.assertTrue(all(len(v)==7 and v[6]==f.ORDERED for v in rows.values()))
     self.assertNotIn("magazynu",learned);self.assertNotIn("Poludnie.csv",learned);self.assertNotIn("Suma:",learned)
    if i in (15,16,17):self.assertEqual(f.stored(self.state.chat),learned)
    if i in (22,23,34):self.assertEqual(f.stored(self.state.chat),"{}")
    if i==30:self.assertNotIn("wcześniej potwierdzony wybór",a);self.assertIn("2. "+IMPORT,a)
    if i==33:
     self.assertIn("wcześniej potwierdzony wybór",a);self.assertNotIn("Pominąłem",a)
     rows=f.load(f.stored(self.state.chat));self.assertEqual(len({v[1] for v in rows.values()}),2);self.assertTrue(all(f.ordered(v) for v in rows.values()))
  self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
 def test_legacy_and_invalid_cluster_metadata(self):
  for q,e,_ in STEPS[:8]:self.assertIn(e,self.send(q))
  raw=f.stored(self.state.chat);d=f.load(raw);legacy={k:v[:6]+["a"*64] for k,v in d.items()};self.assertEqual(f.load(json.dumps(legacy)),legacy)
  broken={k:v[:6]+["bad"] for k,v in d.items()}
  with self.assertRaises(ValueError):f.load(json.dumps(broken))
  self.assertIn("1. "+NORTH,self.send(SEARCH+Q2))
  anchor=self.state.chat.last_anchor();anchor["adaptive_members068"]={k:["a"*64,"b"*64] for k in anchor["keys"]}
  answer,detail=r.handle(self.state.chat,("select",2),anchor)
  self.assertIn("Wybrany zapamiętany odczyt",answer);self.assertNotIn("adaptive_cluster068",detail)
 def test_precedence_hash_teaching_and_private_guard(self):
  self.assertIsNone(g.interpret(LEARN+HASH_LABEL+" => "+HASH_CMD))
  self.assertIn("Zapamiętałem poprawkę intencji",self.send(LEARN+HASH_LABEL+" => "+HASH_CMD))
  q=LEARN+HASH_LABEL+" => Oblicz SHA-256 pliku kody_dostepowe.txt"
  self.assertEqual(g.interpret(q).mode,"hold")
 def test_negative_winner_blocks_new_context_not_hides(self):
  for q,e,_ in STEPS[:12]:self.assertIn(e,self.send(q))
  a=self.send(SEARCH+Q3);self.assertIn("1. "+NORTH,a);self.assertNotIn("sugeruję",a)
  self.send(SEL+"2");self.assertIn("Zapamiętałem odrzucenie",self.send(NO))
  a=self.send(SEARCH+U1)
  self.assertIn("1. "+NORTH,a);self.assertIn("2. "+SOUTH,a);self.assertNotIn("sugeruję",a);self.assertNotIn("Pominąłem",a)
 def test_only_one_distinct_context_never_generalizes(self):
  for q,e,_ in STEPS[:8]:self.assertIn(e,self.send(q))
  self.assertIn("1. "+SOUTH,self.send(SEARCH+Q1));self.send(SEL+"1");self.send(SOUTH_CMD);self.send(YES)
  self.assertEqual(len(f.load(f.stored(self.state.chat))),1)
  a=self.send(SEARCH+U1);self.assertIn("1. "+NORTH,a);self.assertNotIn("sugeruję",a)
 def test_ordered_context_unicode_whitespace_and_legacy_no_rank(self):
  from agent import digest
  self.assertEqual(f.context("Pokaż  wynik obrotów"),f.context("POKAŻ wynik obrotów?"))
  self.assertNotEqual(f.context("Pokaż koszt sądu"),f.context("Pokaż koszt sadu"))
  self.assertNotEqual(f.context(QUERY_EXPORT),f.context(QUERY_IMPORT))
  self.assertEqual(r.tokens(QUERY_EXPORT),r.tokens(QUERY_IMPORT))
  for q,e,_ in STEPS[:8]:self.assertIn(e,self.send(q))
  raw=f.stored(self.state.chat);row=next(iter(f.load(raw).values()))
  legacy_ctx=digest("\n".join(sorted(r.tokens(Q1))));legacy=row[:6];legacy[1]=legacy_ctx
  legacy_key=f.rowkey(*legacy[:3]);value=json.dumps({legacy_key:legacy})
  self.state.chat.db.execute("UPDATE chat_options SET value=? WHERE name=?",(value,f.KEY));self.state.chat.db.commit()
  a=self.send(SEARCH+Q1);self.assertIn("1. "+NORTH,a);self.assertNotIn("wcześniej potwierdzony wybór",a)
  self.assertIn("Starsze wybory (1)",self.send("Pokaz wybory zapamietanych odczytow"));self.assertEqual(f.stored(self.state.chat),value)
  self.send(SEARCH+Q1);anchor=self.state.chat.last_anchor();anchor.pop("context_version")
  self.assertEqual(r.handle(self.state.chat,("select",2),anchor)[0],r.STALE)
  self.send(SEARCH+Q1);self.send(SEL+"2");self.send(SOUTH_CMD);self.send(YES)
  self.assertEqual(len(f.load(f.stored(self.state.chat))),2)
  self.assertIn("1. "+SOUTH,self.send(SEARCH+Q1))
  self.send("Usun wybory zapamietanych odczytow");self.assertEqual(f.stored(self.state.chat),"{}")
