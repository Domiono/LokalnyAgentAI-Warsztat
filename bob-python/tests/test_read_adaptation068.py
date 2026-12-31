"""Actual State feedback adaptation, privacy/legacy/negative proof."""
import tempfile,json,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,read_feedback067 as f,intent_corrections066 as lessons,intent_retrieve066 as r,read_adaptation068 as ad,goal_flow068 as g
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
    if i in (3,4,8,16,21,23):self.assertNotIn("sugeruję na podstawie podobnych",a)
    if i in (12,15,17):self.assertIn("1. "+SOUTH,a);self.assertIn("2. "+NORTH,a)
    if i==14:
     learned=f.stored(self.state.chat);rows=f.load(learned)
     self.assertEqual(len(rows),3);self.assertTrue(all(len(v)==7 for v in rows.values()))
     self.assertNotIn("magazynu",learned);self.assertNotIn("Poludnie.csv",learned);self.assertNotIn("Suma:",learned)
    if i in (15,16,17):self.assertEqual(f.stored(self.state.chat),learned)
    if i>=22:self.assertEqual(f.stored(self.state.chat),"{}")
  self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
 def test_legacy_and_invalid_cluster_metadata(self):
  for q,e,_ in STEPS[:8]:self.assertIn(e,self.send(q))
  raw=f.stored(self.state.chat);d=f.load(raw);legacy={k:v[:6] for k,v in d.items()};self.assertEqual(f.load(json.dumps(legacy)),legacy)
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
  a=self.send(SEARCH+Q3);self.assertIn("1. "+SOUTH,a);self.assertIn("sugeruję",a)
  self.send(SEL+"1");self.assertIn("Zapamiętałem odrzucenie",self.send(NO))
  a=self.send(SEARCH+U1)
  self.assertIn("1. "+NORTH,a);self.assertIn("2. "+SOUTH,a);self.assertNotIn("sugeruję",a);self.assertNotIn("Pominąłem",a)
 def test_only_one_distinct_context_never_generalizes(self):
  for q,e,_ in STEPS[:8]:self.assertIn(e,self.send(q))
  self.assertIn("1. "+SOUTH,self.send(SEARCH+Q1));self.send(SEL+"1");self.send(SOUTH_CMD);self.send(YES)
  self.assertEqual(len(f.load(f.stored(self.state.chat))),1)
  a=self.send(SEARCH+U1);self.assertIn("1. "+NORTH,a);self.assertNotIn("sugeruję",a)
