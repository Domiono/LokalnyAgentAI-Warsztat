import base64,hashlib,json,tempfile,unittest
from unittest.mock import patch
import github_overview061 as ov,gui
from agent import Memory,Workspace
R="demo/atlas";U="https://github.com/"+R
META={"full_name":R,"html_url":U,"private":False,"visibility":"public","archived":True,"disabled":False,"fork":False,"stargazers_count":32,"forks_count":4,"open_issues_count":3,"default_branch":"main","pushed_at":"2026-01-02T03:04:05Z","license":{"spdx_id":"MIT"}}
BODY=b"# Example\n\nA small public example for reading documentation, without downloading code.\n\n"
README={"path":"README.md","type":"file","encoding":"base64","size":len(BODY),"sha":hashlib.sha1(f"blob {len(BODY)}\0".encode()+BODY).hexdigest(),"html_url":U+"/blob/main/README.md","content":base64.b64encode(BODY).decode()}
def raw(v):return json.dumps(v).encode()
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected inference")
class TestOverview(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(ov.request("Oceń repozytorium demo/atlas pod kątem wykorzystania"),(R,0))
  self.assertEqual(ov.request("Sprawdź repozytorium 1"),("",1))
  self.assertIsNone(ov.request("Nie sprawdzaj repozytorium demo/atlas"))
  self.assertEqual(ov.selected({"kind":"search","scope":"github","links":[{"url":U}]},1),R)
  with self.assertRaises(ValueError):ov.selected({"kind":"search","scope":"github","links":[{"url":U+"/issues/2"}]},1)
  for override in ({"private":True},{"full_name":"another/repo"},{"pushed_at":"2026-02-31T03:04:05Z"},{"stargazers_count":True}):
   with self.assertRaises(ValueError):ov.metadata(raw({**META,**override}),R)
  for override in ({"sha":"0"*40},{"html_url":"https://example.org/README.md"},{"path":"secret.md"},{"type":"symlink"}):
   with self.assertRaises(ValueError):ov.readme(raw({**README,**override}),R)
 def test_contiguous_quote(self):
  self.assertEqual(ov.plain_excerpt("An unsafe introductory line starts here.\nhttps://example.org\nThis must not become a quotation.\n\nA safe independent paragraph contains enough words."),"A safe independent paragraph contains enough words.")
  self.assertEqual(ov.plain_excerpt("An unsafe introductory line starts here.\nhttps://example.org\nThis must not become a quotation."),"")
  self.assertEqual(ov.plain_excerpt("One coherent paragraph has several words.\nAnother sentence follows within this paragraph."),"One coherent paragraph has several words. Another sentence follows within this paragraph.")
  self.assertEqual(ov.plain_excerpt("~~~python\n\nDo not treat this as prose inside code.\n\n~~~\n\nA safe independent paragraph contains enough words."),"A safe independent paragraph contains enough words.")
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(":memory:");s=gui.State(Workspace(d),m,NoModel())
   with patch.object(ov,"fetch",side_effect=[raw(META),raw(README),raw(META),OSError("unavailable")]) as get:
    self.assertIn("Nie potwierdziłem publicznych informacji",s.action("chat_send",{"text":"Sprawdź repozytorium 1"})["answer"]);self.assertEqual(get.call_count,0)
    r=s.action("chat_send",{"text":"Sprawdź repozytorium demo/atlas czy jest aktywne"});self.assertIn("zarchiwizowane",r["answer"]);self.assertIn("MIT",r["answer"]);self.assertIn("zweryfikowany blob",r["answer"]);self.assertIn("A small public example",r["answer"]);self.assertEqual(get.call_count,2);self.assertEqual([row["url"] for row in s.chat.last_anchor()["links"]],[U,README["html_url"]])
    r=s.action("chat_send",{"text":"Sprawdź repozytorium demo/atlas"});self.assertIn("Nie potwierdziłem README",r["answer"]);self.assertIn("zarchiwizowane",r["answer"]);self.assertEqual([row["url"] for row in s.chat.last_anchor()["links"]],[U]);self.assertEqual(get.call_count,4)
   m.db.close()
if __name__=="__main__":unittest.main()
