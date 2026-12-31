import tempfile,unittest,hashlib
from pathlib import Path
from unittest.mock import patch
from contextlib import ExitStack
from agent import Workspace,Memory
import gui,goal_flow068 as g,natural_read_plan066 as legacy,observation_groups069 as grouped
from test_goal_flow068 import NoModel
from observation_groups_fixture069 import *
class Grouped(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  for n,b in FILES.items():(self.root/n).write_bytes(b)
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def send(self,q):
  with patch("research.run",side_effect=AssertionError("no network")):return self.state.action("chat_send",{"text":q})["answer"]
 def reads(self,stack):
  calls=[]
  for k,m in (("hash",legacy.artifact.file_hash055),("png",legacy.artifact.png_info052),("wav",legacy.artifact.wav_check055),("csvstructure",legacy.artifact.csv_check053),("json",legacy.artifact.json_keys052),("glb",legacy.artifact.glb_bounds059),("glbmeta",legacy.artifact.glb_summary053),("zip",legacy.artifact.zip_metadata056)):
   real=m.run
   def hook(w,path,*args,_k=k,_r=real):calls.append((_k,path));return _r(w,path,*args)
   stack.enter_context(patch.object(m,"run",side_effect=hook))
  return calls
 def test_bound_natural_groups_actual_read_provenance(self):
  for q,w in CASES[:11]:
   with self.subTest(q=q):
    with ExitStack() as stack:
     calls=self.reads(stack);a=self.send(q)
    self.assertEqual(tuple(calls),w,a)
    self.assertIn(f"{len(w)}/{len(w)} ma odczyt",a)
    ev=g.saved_evidence(self.state.chat,self.state.chat.last_anchor());self.assertIsNotNone(ev);self.assertEqual(tuple((s.kind,s.path) for s in ev[0]),w)
    self.assertFalse(self.state.w.pending);self.assertFalse(self.state.w.groups)
  self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
 def test_ambiguity_or_unsupported_scope_never_runs_prefix(self):
  for q,_ in CASES[11:-1]:
   with self.subTest(q=q),ExitStack() as stack:
    calls=self.reads(stack);a=self.send(q);self.assertEqual(calls,[],a);self.assertIn("Nie potwierdziłem każdego żądanego wyniku",a)
 def test_all_paths_preflight_and_resume_remaining_distinct_steps(self):
  with ExitStack() as stack:
   calls=self.reads(stack);a=self.send(MISSING);self.assertIn("Nie znalazłem dostępnego pliku Brak.wav",a);self.assertEqual(calls,[])
  (self.root/"Brak.wav").write_bytes(b"bad")
  with ExitStack() as stack:
   calls=self.reads(stack);a=self.send("Brak.wav");self.assertIn("2/3 ma odczyt",a);self.assertEqual(calls,[*STEPS[:2],("wav","Brak.wav")])
  (self.root/"Brak.wav").write_bytes(FILES["Nagranie.wav"])
  self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  with ExitStack() as stack:
   calls=self.reads(stack);a=self.send("Wznów plan");self.assertIn("3/3 ma odczyt",a);self.assertEqual(calls,[("wav","Brak.wav")])
  with ExitStack() as stack:
   calls=self.reads(stack);a=self.send("Wznów plan");self.assertIn("z czasu wcześniejszego odczytu",a);self.assertEqual(calls,[])
 def test_same_file_ambiguity_resolves_once_for_both_metrics(self):
  (self.root/"Baner.png").unlink()
  for d in ("a","b"):
   (self.root/d).mkdir();(self.root/d/"Baner.png").write_bytes(FILES["Baner.png"])
  with ExitStack() as stack:
   calls=self.reads(stack);a=self.send(SINGLE);self.assertIn("Nie zgaduję pliku Baner.png",a);self.assertEqual(calls,[])
  with ExitStack() as stack:
   calls=self.reads(stack);a=self.send("2");self.assertIn("2/2 ma odczyt",a);self.assertEqual(calls,[("png","b/Baner.png"),("hash","b/Baner.png")])
 def test_full_scope_limit_never_dispatches_partial_plan(self):
  q="Podaj wymiary Baner.png i jego SHA-256, w Dane.csv liczbę kolumn i jego SHA-256, w Config.json liczbę powtórzonych kluczy i jego SHA-256, a w Nagranie.wav liczbę kanałów."
  with ExitStack() as stack:
   calls=self.reads(stack);a=self.send(q);self.assertEqual(calls,[],a);self.assertIn("maksymalnie sześć podstawowych pomiarów",a)
 def test_duplicate_pair_and_order_not_authorized(self):
  x=g.interpret(GOAL);self.assertEqual(g.candidates(x,x.targets),list(STEPS));self.assertIsNone(g.candidates(x,x.targets[::-1]))
  dup=g.Goal("paired",("Baner.png","Baner.png","Baner.png"),(".png",),paired=("png","png","hash"))
  self.assertIsNone(g.candidates(dup,dup.targets))
