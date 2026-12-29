import unittest,tempfile
import source_links053,gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class TestLinks(unittest.TestCase):
 def test_original_numbers_and_no_unread(self):
  a={"kind":"research","sources":["https://example.org/a","https://example.net/b","https://example.com/c"],"read_sources":[{"kind":"web","url":"https://example.org/different","excerpts":["x"]},{"kind":"web","url":"https://example.net/b","excerpts":["valid"]},{"kind":"web","url":"https://example.com/c","excerpts":[]}]}
  self.assertEqual(source_links053.verified(a),[(2,"https://example.net/b")])
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   s.chat.result("saved example",anchor=a)
   row=s.chat.history()[-1];self.assertEqual(row["source_numbers"],[2]);self.assertEqual(row["sources"],["https://example.net/b"])
   mem.db.close()
 def test_bad_types_and_other_anchor_kind(self):
  for a in (None,{"kind":"research","sources":["https://example.org/"]},{"kind":"research","sources":{"x":"https://example.org/"}}):
   self.assertEqual(source_links053.verified(a),[])
  self.assertEqual(source_links053.verified({"kind":"grounded","sources":["http://example.org/","https://example.net/"]}),[(2,"https://example.net/")])
if __name__=="__main__":unittest.main()
