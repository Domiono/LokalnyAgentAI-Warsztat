import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui
from review_revision_fixture069 import *
class ReviewedOrdinaryProposal(unittest.TestCase):
 def test_actual_review_marker_survives_generic_revision(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   mem=Memory(":memory:");s=gui.State(Workspace(root),mem,gui.PhotoOnlyModel())
   try:
    send=lambda q:s.action("chat_send",{"text":q})["answer"]
    self.assertIn("Przygotowałem ograniczoną poprawkę",send(PREP))
    k=next(iter(s.w.pending));row=s.w.pending[k]
    self.assertEqual(set(row),{"path","old","text","exact_old"});self.assertEqual(row["text"].encode(),EXPECTED_DRAFT)
    for n,b in DEPENDENTS.items():(root/n).write_bytes(b)
    result=send(REVIEW);self.assertIn("utracone 3",result);self.assertIn("invoice.py:1 korzysta z Price.py",result)
    marker=row["review_checks068"].copy()
    self.assertIn(BAD_REVISION,send(Q));self.assertEqual(list(s.w.pending),[k]);self.assertEqual(row["text"].encode(),EXPECTED_DRAFT);self.assertEqual(row["review_checks068"],marker)
    with self.assertRaisesRegex(ValueError,REGRESSION):s.action("apply",{"id":k})
    for n,b in {**FILES,**DEPENDENTS}.items():self.assertEqual((root/n).read_bytes(),b)
   finally:mem.db.close()
