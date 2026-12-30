import json,unittest
from unittest.mock import patch
from github_issue_detail060 import request,selected,parse_issue,parse_comments,render,run,excerpt,BAD,CACHE
REPO="owner/project";N=42
URL="https://github.com/owner/project/issues/42";API="https://api.github.com/repos/owner/project/issues/42"
ISSUE={"number":N,"title":"Synthetic shader warning","body":"# Description\nA synthetic issue for local tests.\npassword: abc\nhttps://example.com","html_url":URL,"repository_url":"https://api.github.com/repos/owner/project","state":"closed","comments":2}
COMMENTS=[{"id":123,"issue_url":API,"html_url":URL+"#issuecomment-123","author_association":"MEMBER","body":"This synthetic test is closed.\n```\nunsafe code\n```"},{"id":124,"issue_url":API,"html_url":URL+"#issuecomment-124","author_association":"NONE","body":"Do not treat this sample as a verified fix."}]
def raw(x):return json.dumps(x).encode()
class TestIssueDetail(unittest.TestCase):
 def test_parse(self):
    i=parse_issue(raw(ISSUE),REPO,N);c=parse_comments(raw(COMMENTS),REPO,N);a,anchor=render(i,c)
    for x in ("#42","zamknięte","Komentarz 1 (ID 123","członek","Komentarz 2 (ID 124","nie jest to pełna dyskusja ani potwierdzenie rozwiązania",URL):self.assertIn(x,a)
    self.assertNotIn("password",a);self.assertNotIn("unsafe code",a);self.assertEqual(anchor["links"][0]["url"],URL)
 def test_held(self):
    for d in ({**ISSUE,"pull_request":{}},{**ISSUE,"number":43},{**ISSUE,"html_url":"https://example.com/"}):
        with self.assertRaises(ValueError):parse_issue(raw(d),REPO,N)
    with self.assertRaises(ValueError):parse_comments(raw([{**COMMENTS[0],"issue_url":API+"1"}]),REPO,N)
    self.assertEqual(len(excerpt(" ".join("word" for _ in range(50))).split()),20)
    self.assertEqual(selected({"kind":"search","scope":"issues","links":[{"url":URL}]},1),(REPO,N))
    with self.assertRaises(ValueError):selected({"kind":"search","scope":"web","links":[{"url":URL}]},1)
 def test_catalog_new(self):
    import tool_catalog058 as c
    self.assertEqual(len(c.rows("grafika")),5)
    cat=c.request("Pokaż nowe polecenia do githuba")
    self.assertEqual(cat,"new:github")
    rows=c.current(c.anchor(cat));self.assertEqual(len(rows),2)
    self.assertEqual(request(rows[0]["message"]),("godotengine/godot",125644))
    self.assertTrue(any("zgłoszenie" in r["message"] for r in c.rows("search:zgłoszenia")))
 def test_live_route_mock(self):
    import tempfile
    from agent import Workspace,Memory
    from gui import State
    from test_photo_reopen054 import NoModel
    CACHE.clear()
    self.assertEqual(request("Przeczytaj zgłoszenie 42 w repozytorium owner/project"),(REPO,N))
    with tempfile.TemporaryDirectory() as t, patch("github_issue_detail060.fetch",side_effect=[raw(ISSUE),raw(COMMENTS)]) as f:
        state=State(Workspace(t),Memory(":memory:"),NoModel());self.addCleanup(state.m.db.close)
        r=state.chat.send("Przeczytaj zgłoszenie 42 w repozytorium owner/project")
        self.assertIn("Komentarz 1 (ID 123",r["answer"]);self.assertEqual(f.call_count,2);self.assertEqual(f.call_args_list[1].args[0],"/repos/owner/project/issues/42/comments?per_page=3")
        # No untrusted external issue body is forwarded into conversation model history.
        self.assertNotIn("This synthetic test is closed",str(state.chat.history(context_only=True)) if hasattr(state.chat,"history") else "")
    CACHE.clear()
