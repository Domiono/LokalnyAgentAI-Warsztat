import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,project_diagnose065 as a
from project_diagnose_fixture065 import *
class Project(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():
   f=self.root/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def test_actual_natural_project_diagnosis(self):
  self.state.action("chat_send",{"text":SAVE})
  got=self.state.action("chat_send",{"text":TASK})["answer"]
  for expected in ("Znaleziska: 4","zapisane próby 1/2","core/logic.py:2","pkg/app.py:1","Price.py — Nie przechodzi 1/2","G.gd — Ograniczona kontrola GDScript"):self.assertIn(expected,got)
  self.assertLess(got.index("core/logic.py:2"),got.index("pkg/app.py:1"))
  for k,v in FILES.items():self.assertEqual((self.root/k).read_bytes(),v)
  self.assertFalse(self.state.w.pending);self.assertFalse(self.state.w.groups)
 def test_race(self):
  self.state.action("chat_send",{"text":SAVE});actual=a.inspect
  def race(*args):
   ans=actual(*args);(self.root/"Price.py").write_text("x=1");return ans
  with patch.object(a,"inspect",side_effect=race):self.assertIn(a.STALE,self.state.action("chat_send",{"text":TASK})["answer"])
 def test_narrow_and_creative_not_intercepted(self):
  for t in ("Przycisk nie reaguje","Napisz bajkę o projekcie","Zdiagnozuj cały projekt, który planujesz"):self.assertFalse(a.request(t))
 def test_test_data_race_held(self):
  self.state.action("chat_send",{"text":SAVE});actual=a.inspect
  def race(*args):
   ans=actual(*args);self.mem.db.execute("UPDATE chat_options SET value='{}' WHERE name='saved_math_cases059'");return ans
  with patch.object(a,"inspect",side_effect=race):self.assertIn(a.STALE,self.state.action("chat_send",{"text":TASK})["answer"])
