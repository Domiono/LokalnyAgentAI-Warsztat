import unittest,tempfile
from pathlib import Path
import diagnosis
from diagnosis_ranking_fixture065 import CASES
from agent import Workspace,Memory,Agent
# Frozen pre-change scoring formula from diagnosis.py: substring matching over
# filenames and every raw line, including comments and strings.
def baseline(files,task):
 keys=diagnosis.keywords(task);rows=[]
 for path,source in files.items():
  seen=set();hits=0
  for line in source.splitlines():
   matched=[k for k in keys if k in diagnosis.folded(line)]
   if matched:seen.update(matched);hits+=1
  score=8*sum(k in diagnosis.folded(path) for k in keys)+3*len(seen)+min(hits,6)
  rows.append((diagnosis.is_test(path),-score,path))
 return sorted(rows)[0][2]
class Ranking(unittest.TestCase):
 def test_heldout_projects(self):
  before=after=0
  for task,expected,files in CASES:
   before+=baseline(files,task)==expected
   result=diagnosis.rank_sources(list(files),files.__getitem__,task)
   best=result["candidates"][0]
   after+=best["path"]==expected
   with self.subTest(task=task):
    self.assertEqual(best["path"],expected)
    self.assertTrue(best.get("dependencies"))
    ev=best["dependencies"][0]
    self.assertIn(ev["caller"],files)
    self.assertFalse(diagnosis.is_test(best["path"]))
  print(f"HELDOUT rank top1: baseline {before}/{len(CASES)}, current {after}/{len(CASES)}")
  self.assertGreater(after,before)
 def test_actual_ui_entrypoint_state(self):
  import gui
  class NoModel:
   def complete(self,*a):raise AssertionError
  for task,expected,files in CASES:
   with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    for k,v in files.items():
     f=root/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(v,encoding="utf-8")
    mem=Memory(":memory:");state=gui.State(Workspace(root),mem,NoModel())
    try:
     answer=state.action("chat_send",{"text":"Gdzie szukać przyczyny: "+task})["answer"]
     self.assertIn("1. "+expected,answer);self.assertIn("Jawne wywołanie z",answer)
     self.assertFalse(state.w.pending)
    finally:mem.db.close()
 def test_shadow_and_fake_import_held(self):
  cases=[
   {"ui.py":"from core import discount\ndiscount=another\nresult=discount(5,2)\n","core.py":"def discount(x,y):\n return 0\n"},
   {"ui.py":"note=\"from core import discount\"\n# discount(5,2)\n","core.py":"def discount(x,y):\n return 0\n"},
   {"ui.py":"from core import discount\ndef handler(discount):\n return discount(5,2)\n","core.py":"def discount(x,y):\n return 0\n"},
   {"ui.py":"from core import discount\nfrom second import discount\nresult=discount(5,2)\n","core.py":"def discount(x,y):\n return 0\n","second.py":"def discount(x,y):\n return 0\n"},
  ]
  for files in cases:
   result=diagnosis.rank_sources(list(files),files.__getitem__,"Rabat nie działa")
   for row in result["candidates"]:self.assertFalse(row.get("dependencies"))
 def test_source_privacy_and_limits(self):
  files={"main.py":"from core import discount\nresult=discount(5,2)\n","core.py":"def discount(x,y):\n return 0\n","oversize.py":"x"*15000}
  got=diagnosis.rank_sources(list(files),files.__getitem__,"Rabat nie działa")
  self.assertTrue(got["limited"]);self.assertNotIn("oversize.py",[c["path"] for c in got["candidates"]])
