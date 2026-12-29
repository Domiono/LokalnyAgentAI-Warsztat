import unittest,tempfile
from unittest.mock import patch
from agent import Workspace,Memory
from github_control import RepoSession,Journal
import gui,github_readiness053
class NoModel:
 def complete(self,*a):raise AssertionError
class Fake:
 def __init__(self):self.calls=[];self.fail=False;self.workflow_fail=False
 def request(self,m,p,d=None):
  assert m=="GET" and d is None;self.calls.append(p)
  if p=="/repos/Example/Project":
   return (401,{}) if self.fail else (200,{"full_name":"Example/Project","default_branch":"main","private":True})
  if p.endswith("/actions/workflows?per_page=30"):return (403,{}) if self.workflow_fail else (200,{"workflows":[{"state":"active"},{"state":"disabled_manually"}]})
  raise AssertionError(p)
class TestReady(unittest.TestCase):
 def test_actual_no_write(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel());f=Fake();s.repo=RepoSession("Example","Project",f,Journal(mem.db));f.calls.clear()
   out=s.action("chat_send",{"text":"Sprawdź połączenie z GitHubem"})["answer"];self.assertIn("potwierdzony: Example/Project",out);self.assertIn("wynikach: 1",out);self.assertIn("Nie sprawdzałem uprawnień zapisu",out);self.assertEqual(f.calls,["/repos/Example/Project","/repos/Example/Project/actions/workflows?per_page=30"])
   f.workflow_fail=True;self.assertIn("Nie potwierdziłem odczytu workflow",s.action("chat_send",{"text":"Czy GitHub działa?"})["answer"])
   f.fail=True;f.calls.clear();self.assertIn("Nie potwierdziłem aktualnego odczytu",s.action("chat_send",{"text":"Sprawdź dostęp do GitHuba"})["answer"]);self.assertEqual(len(f.calls),1)
   mem.db.close()
 def test_public_no_session(self):
  with patch.object(github_readiness053,"public_status",return_value=True):
   self.assertIn("Brak połączonej sesji",github_readiness053.report(None))
if __name__=="__main__":unittest.main()
