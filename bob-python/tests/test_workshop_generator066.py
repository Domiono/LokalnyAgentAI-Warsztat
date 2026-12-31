import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
from github_control import RepoSession,Transport,GitHubError
from workshop_generator066 import check,Unavailable
from workshop_fixture066 import LocalWorkshop,PREFIX,WF,SHA,BRANCH
from template_preset import parse
class TestWorkshop(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  self.fixture=LocalWorkshop();self.api=patch("github_control.API",self.fixture.url);self.api.start()
  self.env=patch.dict(os.environ,{"HOME":self.tmp.name,"USERPROFILE":self.tmp.name});self.env.start()
  self.s=State(Workspace(self.root),Memory(":memory:"),PhotoOnlyModel(),False)
  self.repo=RepoSession("Example","Workshop",Transport("github_pat_synthetic"),self.s.journal);self.s.repo=self.repo
 def tearDown(self):
  self.s.m.db.close();self.fixture.close();self.api.stop();self.env.stop();self.tmp.cleanup()
 def test_active_beyond_first30_exact_and_no_write(self):
  self.assertEqual(len(self.repo.workflows()),30)
  self.fixture.calls.clear()
  out=check(self.repo,"model3d");self.assertIn("jest aktywny",out);self.assertIn("odczyt creative/recipe.json potwierdzony",out)
  self.assertEqual(self.fixture.calls[0],("GET",PREFIX+WF))
  self.assertFalse(any("per_page=30" in p for _,p in self.fixture.calls))
  result=self.s.chat.stage("model3d",parse("Zrób model 3D krzesła"))
  self.assertIn("plan",result);self.assertEqual(self.s.chat.flow["workflow"],"733");self.assertEqual(self.s.chat.flow["workflow_path"],".github/workflows/creative.yml")
  self.repo.journal.remember_branch(self.repo.key,BRANCH,"main",SHA)
  plan=self.repo.plan_dispatch("733",BRANCH,expected_path=".github/workflows/creative.yml")
  self.fixture.wid=734
  with self.assertRaisesRegex(GitHubError,"Identyfikator generatora zmienił"):self.repo.execute(plan.id,"TAK")
  self.assertTrue(all(m=="GET" for m,p in self.fixture.calls))
  self.assertFalse(any("per_page=30" in p for _,p in self.fixture.calls))
 def test_status_distinguished_without_wrong_dispatch(self):
  for mode,expected in [("missing","HTTP 404"),("unauthorized","HTTP 401"),("limited","HTTP 403"),("disabled","nie jest aktywny"),("mismatch","inną ścieżkę")]:
   self.fixture.mode=mode;self.fixture.calls.clear()
   msg=check(self.repo,"model3d");self.assertIn(expected,msg);self.assertIn("Nie uruchomiłem",msg)
   self.assertEqual(self.fixture.calls,[("GET",PREFIX+WF)])
  self.fixture.mode="disabled"
  result=self.s.chat.stage("model3d",parse("Zrób model 3D krzesła"))
  self.assertIn("nie jest aktywny",result["answer"]);self.assertIn("Nie uruchomiłem",result["answer"]);self.assertNotIn("plan",result)
  self.assertIsNone(self.s.chat.flow);self.assertFalse(self.repo.plans)
  self.assertTrue(all(m=="GET" for m,p in self.fixture.calls))
  self.fixture.mode="active";result=self.s.chat.stage("model3d",parse("Zrób model 3D krzesła"))
  self.assertIn("plan",result)
 def test_unallowlisted_path_rejected_before_network(self):
  self.fixture.calls.clear()
  with self.assertRaises(ValueError):self.repo.named_workflow066(".github/workflows/unknown.yml")
  self.assertEqual(self.fixture.calls,[])
if __name__=="__main__":unittest.main()
