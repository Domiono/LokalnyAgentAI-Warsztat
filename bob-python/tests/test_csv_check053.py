import unittest,tempfile
from pathlib import Path
import csv_check053 as c,gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class TestCSV(unittest.TestCase):
 def test_quoted_and_mismatch(self):
  raw='\ufeffname;name;\r\n"synthetic;one";"contains\nnewline";value\r\nfoo;bar\r\n'
  result=c.report(raw)
  self.assertIn("separator średnik",result);self.assertIn("kolumny 3",result);self.assertIn("rekordy danych 2",result);self.assertIn("puste nagłówki 1",result);self.assertIn("powtórzone nagłówki 1",result);self.assertIn("innej liczbie kolumn 1",result);self.assertIn("kolumn: 3.",result);self.assertNotIn("synthetic",result);self.assertNotIn("newline",result)
 def test_ambiguous_malformed_and_bounds(self):
  for data in ["a;b,c\n1;2,3","a,b\n\"never closed", "a,b\n"+("x,y\n"*1001),"single"]:
   self.assertIn("Nie potwierdziłem",c.report(data))
  self.assertIn("separator przecinek",c.report('a,b\n"escaped ""quote""",1'))
  self.assertIn("separator tabulator",c.report("a\tb\n1\t2"))
 def test_chat_read_only(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"table.csv";raw=b"row;value\n1;private_value\n2\n";p.write_bytes(raw)
   m=Memory(":memory:");s=gui.State(Workspace(d),m,NoModel())
   out=s.action("chat_send",{"text":"Sprawdź strukturę CSV w pliku table.csv"})["answer"]
   self.assertIn("rekordy danych 2",out);self.assertIn("innej liczbie kolumn 1",out);self.assertNotIn("private_value",out);self.assertEqual(p.read_bytes(),raw)
   self.assertIn("Nie potwierdziłem",s.action("chat_send",{"text":"Sprawdź strukturę CSV w pliku ../private.csv"})["answer"])
   m.db.close()
if __name__=="__main__":unittest.main()
