"""Integration sentinel: Android stale-scope verification must be called in real approve path."""
from pathlib import Path
import re,unittest
JAVA=Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java"
# 0.69 added these exact local-only proof types; they must never disappear
# together from proposal construction, approval, pending revision, or remote hold.
NEW069={
 "androidThemeMarker069":"verifyAndroidTheme069",
 "androidActivityMarker069":"verifyAndroidActivity069",
 "androidIdMarker069":"verifyAndroidId069",
 "esmMarker069":"verifyEsmLink069",
 "jsNumericMarker069":"verifyJsNumeric069",
 "mutableDefaultMarker069":"verifyMutableDefault069",
 "cwdPathMarker069":"verifyCwdPath069",
 "typeCycleMarker069":"verifyTypeCycle069",
 "godotStartMarker069":"verifyGodotStart069",
}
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
  names=["verifySymptomRepair066","verifyPackageImport066","verifyComposition066"]
  for extra in ("verifyGodotSignal066","verifyTraceName066","verifyGodotNode067","verifyTraceKeyword067","verifyTraceAttribute067","verifySchemaDefaults067","verifyTraceFile067","verifyMaskRepair067","verifyInputRepair067","verifyConditionRepair067","verifyCodingWorkflow068","verifyReviewChecks068","verifyGoalRepairFollow068"):
   if ("private void "+extra+"(") in source:names.append(extra)
  names.extend(NEW069.values())
  for name in names:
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
  # Verify the exact remote condition by set rather than order. Appending a
  # reviewed scoped repair must not silently remove any previous marker.
  m=re.search(r"if\((p\.projectExamples065!=null(?:\|\|p\.[A-Za-z0-9_]+!=null)+)\)\{ghStatus\.setText",source)
  self.assertIsNotNone(m,"Missing actual remote scoped hold")
  guards=set(re.findall(r"p\.([A-Za-z0-9_]+)!=null",m.group(1)))
  required={"projectExamples065","symptomMarker066","packageImport066","compositionMarker066"}
  for marker in ("signalMarker066","traceNameMarker066","nodeMarker067","traceKeywordMarker067","traceAttributeMarker067","schemaMarker067","traceFileMarker067","maskMarker067","inputMarker067","conditionMarker067","workflowMarker068"):
   if "next."+marker+"=r.marker" in source:required.add(marker)
  if "draft.reviewMarker068=cross.marker" in source:required.add("reviewMarker068")
  if "change.goalRepairProject068=project" in source:
   required.add("goalRepairProject068")
   self.assertIn("change.goalRepairSource068=ArtifactPhoto.sha(raw)",source)
   self.assertIn("change.goalRepairCount068=count",source)
   self.assertIn("GoalRepairFollow068.snapshot(strictText(raw),p.goalRepairCount068)",source)
  for marker in NEW069:
   self.assertIn("next."+marker+"=r.marker",source,marker)
   required.add(marker)
  self.assertEqual(guards,required)
  # Exact active generic pending-revision guard (it constructs a new Proposal
  # without copying proof). This must protect *all* local-only markers before
  # any candidate/model invocation, not merely happen to refuse later.
  at=source.index("final PendingRevision065.Cmd pendingRevision=")
  before=source[at:source.index("boolean temporary=",at)]
  self.assertIn("chatReply(PendingRevision065.BAD);return;",before)
  for marker in required|{"repairTransfer067"}:
   self.assertIn("draft."+marker+"!=null",before,marker)
  scoped=re.search(r"final boolean scoped066=(.*?);",source)
  self.assertIsNotNone(scoped)
  for marker in NEW069:
   self.assertIn("p."+marker+"!=null",scoped.group(1),marker)

