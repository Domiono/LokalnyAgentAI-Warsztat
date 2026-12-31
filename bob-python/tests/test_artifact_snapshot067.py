"""Actual loopback HTTP; exact snapshot and immutable artifact ID."""
import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
from github_control import RepoSession,Transport,GitHubError
from artifact_snapshot_fixture067 import LocalArtifacts,PREFIX
class Snapshot(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  self.fixture=LocalArtifacts()
  self.boundary=patch("github_control.API",self.fixture.url);self.boundary.start()
  self.s=State(Workspace(self.root),Memory(str(self.root/"memory.sqlite")),PhotoOnlyModel(),False)
  self.s.repo=RepoSession("Example","Workshop",Transport("github_pat_synthetic"),self.s.journal)
  with self.s.chat.db:self.s.chat.db.execute("INSERT INTO chat_runs(repo,run_id) VALUES(?,?)",(self.s.repo.key,"733"))
 def tearDown(self):
  self.assertTrue(all(m=="GET" for m,_ in self.fixture.calls))
  self.s.m.db.close();self.fixture.close();self.boundary.stop();self.tmp.cleanup()
 def test_single_actual_snapshot_and_exact_observed_id(self):
  self.s.chat.poll(explicit=True)
  self.assertEqual(self.fixture.list_reads,1)
  self.assertIn(("GET",PREFIX+"/actions/artifacts/52/zip"),self.fixture.calls)
  self.assertNotIn(("GET",PREFIX+"/actions/artifacts/53/zip"),self.fixture.calls)
  row=self.s.chat.db.execute("SELECT png FROM chat_media").fetchone()
  self.assertEqual(row[0],self.fixture.a);self.assertNotEqual(row[0],self.fixture.b)
  # Compare prior exact logic using same synthetic service after reset.
  self.fixture.list_reads=0;self.fixture.calls.clear();first=self.s.repo.artifacts("733")
  self.assertEqual(first["artifacts"][0]["id"],"52")
  old=self.s.repo.preview_photo("733")
  self.assertEqual(self.fixture.list_reads,2);self.assertEqual(old,self.fixture.b)
  print("Race fixture: old scan+preview used 2 list GETs and alternate ID53; new exact snapshot one list GET, persisted original ID52 bytes")
 def test_known_truncated_list_never_downloaded(self):
  self.fixture.mode="limited";result=self.s.chat.poll(explicit=True)
  self.assertIn("Podgląd nie jest dostępny",result["answer"])
  self.assertEqual(self.fixture.list_reads,1);self.assertFalse(any("/zip" in path for _,path in self.fixture.calls))
 def test_ambiguous_never_downloaded(self):
  self.fixture.mode="ambiguous";result=self.s.chat.poll(explicit=True)
  self.assertIn("Podgląd nie jest dostępny",result["answer"])
  self.assertFalse(any("/zip" in path for _,path in self.fixture.calls))
 def test_wrong_snapshot_rejected_before_fetch_and_expiry_retries(self):
  snap=self.s.repo.artifacts("733");bad=dict(snap,run_url=snap["run_url"].replace("733","734"))
  with self.assertRaises(GitHubError):self.s.repo._preview_snapshot067("733",bad,"photo")
  self.assertFalse(any("/zip" in path for _,path in self.fixture.calls))
  self.fixture.list_reads=0;self.fixture.mode="expired"
  self.s.chat.poll(explicit=True)
  row=self.s.chat.db.execute("SELECT run_id,attempts FROM chat_runs WHERE repo=?",(self.s.repo.key,)).fetchone()
  self.assertEqual(row,("733",1));self.assertNotIn(("GET",PREFIX+"/actions/artifacts/53/zip"),self.fixture.calls)
if __name__=="__main__":unittest.main()
