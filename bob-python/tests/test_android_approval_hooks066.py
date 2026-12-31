"""Integration sentinel: Android stale-scope verification must be called in real approve path."""
from pathlib import Path
import re,unittest
JAVA=Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java"
class AndroidApprovalWiring(unittest.TestCase):
 def test_both_specialized_guards_called_before_any_single_write(self):
  source=JAVA.read_text(encoding="utf-8")
  start=source.index("private void approve(){")
  end=source.index("private GitHubControl.Store makeStore()",start)
  approve=source[start:end]
  single=approve[approve.index('setTitle("Zapisać zmianę?")'):]
  self.assertIn("verifyProjectExamples065(p,null)",single)
  self.assertIn("approvalRegression065(p,null)",single)
  write=single.index("Undo050.Record undoRecord=null")
  final_write=single.index("VerifiedSave049.writeVerified")
  for name in ("verifySymptomRepair066","verifyPackageImport066","verifyComposition066"):
   matches=[m for m in re.finditer(r"try\{"+name+r"\(p\);\}",single)]
   self.assertEqual(len(matches),2,f"Expected early and final actual call to {name}")
   self.assertLess(matches[0].start(),write)
   self.assertGreater(matches[1].start(),single.index("final Uri target=u"))
   self.assertLess(matches[1].start(),final_write)
   self.assertIn("catch(Exception e)",single[matches[0].start():single.index("\n",matches[0].start())])
   self.assertIn("return;",single[matches[0].start():single.index("\n",matches[0].start())])
  self.assertIn("scoped066&&(u==null||p.old==null)",single[:single.index("DocumentsContract.createDocument")])
  final_guard=single[single.index("if(scoped066){"):final_write]
  self.assertIn("undoStore().save(previousUndo066)",final_guard)
  self.assertIn("chatReply(scopeError066);return;",final_guard)
 def test_marker_assignment_and_remote_hold_remain(self):
  source=JAVA.read_text(encoding="utf-8")
  self.assertIn("next.symptomMarker066=r.marker",source)
  self.assertIn("next.packageImport066=r.marker",source)
  self.assertIn("next.compositionMarker066=r.marker",source)
  self.assertRegex(source,r"if\(p\.projectExamples065!=null\|\|p\.symptomMarker066!=null\|\|p\.packageImport066!=null\|\|p\.compositionMarker066!=null\)")
