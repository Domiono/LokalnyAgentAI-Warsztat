import sqlite3,json,unittest
from research_resume054 import requested,latest
class TestResume(unittest.TestCase):
 def setUp(self):
  self.db=sqlite3.connect(":memory:")
  self.db.executescript("CREATE TABLE chat_messages(id INTEGER PRIMARY KEY,role TEXT,context_reset INTEGER DEFAULT 0);CREATE TABLE chat_anchors(message_id INTEGER,detail TEXT);")
 def tearDown(self):self.db.close()
 def put(self,a=None,reset=0):
  n=self.db.execute("INSERT INTO chat_messages(role,context_reset) VALUES('assistant',?)",(reset,)).lastrowid
  if a:self.db.execute("INSERT INTO chat_anchors VALUES(?,?)",(n,json.dumps(a)))
 def evidence(self,url="https://example.org/a",valid=True):
  return {"kind":"research","research_query":"fotosynteza","research_all":[{"kind":"web","url":url,"excerpts":["fotosynteza opis"]}] if valid else []}
 def test_resume(self):
  self.assertTrue(requested("Wróć do ostatniego researchu"))
  self.put(self.evidence());self.put({"kind":"writing"});self.put()
  text,a=latest(self.db);self.assertIn("Wróciłem",text);self.assertEqual(a["sources"],["https://example.org/a"])
  self.put(self.evidence("https://example.net/b"));self.put()
  text,a=latest(self.db);self.assertEqual(a["sources"],["https://example.net/b"])
 def test_boundary_and_latest_failure(self):
  self.put(self.evidence());self.put(self.evidence(valid=False));self.put()
  self.assertEqual(latest(self.db),(None,None))
  self.put(self.evidence());self.put(reset=1);self.put()
  self.assertEqual(latest(self.db),(None,None))
