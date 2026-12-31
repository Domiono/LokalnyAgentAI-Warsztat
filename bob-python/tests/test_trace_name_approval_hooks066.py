from pathlib import Path
import re,unittest
JAVA=Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java"
class Tests(unittest.TestCase):
 def test_actual_scope_hook(self):
  source=JAVA.read_text(encoding="utf-8")
  approve=source[source.index('private void approve(){'):source.index('private GitHubControl.Store makeStore()')]
  single=approve[approve.index('setTitle("Zapisać zmianę?")'):]
  matches=list(re.finditer(r"try\{verifyTraceName066\(p\);\}",single))
  self.assertEqual(len(matches),2)
  self.assertLess(matches[0].start(),single.index("Undo050.Record undoRecord=null"))
  self.assertGreater(matches[1].start(),single.index("final Uri target=u"))
  self.assertLess(matches[1].start(),single.index("VerifiedSave049.writeVerified"))
  self.assertIn("p.traceNameMarker066!=null",single[single.index("final boolean scoped066"):single.index("Undo050.Record undoRecord=null")])
 def test_remote_revision_and_privacy(self):
  s=JAVA.read_text(encoding="utf-8")
  self.assertIn("next.traceNameMarker066=r.marker",s)
  self.assertIn("draft.traceNameMarker066!=null",s)
  self.assertRegex(s,r"if\(p\.projectExamples065!=null[^\n]*p\.traceNameMarker066!=null")
  self.assertIn('chatAppend("user",TraceNameRepair066.LABEL)',s)
  self.assertNotRegex(s,r'chatAppend\("user",nameTrace066\)')
