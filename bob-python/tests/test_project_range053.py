import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import gui,project_read
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError("no inference")
class TestRange(unittest.TestCase):
 def test_named_exact_line_range(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/"main.py";content="\n".join(f"# line {i}" if i!=103 else 'api_key = "synthetic_TEST_ONLY"' for i in range(1,151))+"\n";p.write_text(content)
   mem=Memory(":memory:");s=gui.State(Workspace(root),mem,NoModel())
   with patch("public_web.read_url",side_effect=AssertionError("network")):
    out=s.action("chat_send",{"text":"Pokaż wiersze 100–105 w pliku main.py"})["answer"]
    self.assertIn("100: # line 100",out);self.assertIn("105: # line 105",out);self.assertNotIn("99: # line 99",out);self.assertNotIn("106: # line 106",out);self.assertIn("103: [ukryto",out);self.assertNotIn("synthetic_TEST_ONLY",out)
    self.assertIn("149: # line 149",s.action("chat_send",{"text":"Pokaż wiersz 149 w pliku main.py"})["answer"])
    self.assertIn("ma 150 wierszy",s.action("chat_send",{"text":"Pokaż wiersz 151 w pliku main.py"})["answer"])
    with patch.object(s.w,"read",side_effect=AssertionError("invalid range must not read")):
     self.assertIn("do 40 wierszy",s.action("chat_send",{"text":"Pokaż wiersze 1-41 w pliku main.py"})["answer"])
    self.assertEqual(p.read_text(),content);self.assertFalse(any("line 100" in x["content"] for x in s.chat.history(context_only=True) if x["role"]=="assistant"))
   mem.db.close()
 def test_bad_path_held(self):
  with tempfile.TemporaryDirectory() as d:
   w=Workspace(d);x=project_read.command("Pokaż linie 2-3 w pliku ../private.py")
   with self.assertRaises((ValueError,OSError)):project_read.run(w,*x)
if __name__=="__main__":unittest.main()
