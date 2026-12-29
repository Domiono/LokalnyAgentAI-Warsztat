import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
class DirectModel:
 def edit_file(self,path,original,task,lessons,error):
  self.calls+=1
  return original.replace("a-b","a+b")
 def __init__(self):self.calls=0
class DirectDraft(unittest.TestCase):
 def test_named_file_restart_and_new_task_does_not_replace(self):
  with tempfile.TemporaryDirectory() as d:
   base=Path(d);root=base/"project";root.mkdir();f=root/"calc.py";original="def add(a,b):\n    return a-b\n";f.write_text(original)
   model=DirectModel();db=base/"private.db";m=Memory(db);s=State(Workspace(root),m,model)
   with patch("chat_agent.preview_mode",return_value=False),patch("agent.preview_mode",return_value=False):
    r=s.action("chat_send",{"text":"Popraw calc.py, użyj dodawania."});self.assertIn("Możesz do niej wrócić",r["answer"]);key=r["proposals"][0]["id"]
    self.assertEqual(model.calls,1);self.assertEqual(f.read_text(),original)
    r=s.action("chat_send",{"text":"Popraw calc.py, zrób mnożenie."});self.assertIn("Najpierw zapisz",r["answer"]);self.assertEqual(model.calls,1)
   m.db.close();m=Memory(db);s=State(Workspace(root),m,DirectModel());self.assertIn(key,s.w.pending)
   r=s.action("chat_send",{"text":"Wróć do ostatniej poprawki"});self.assertIn("czeka",r["answer"]);self.assertEqual(f.read_text(),original)
   s.action("apply",{"id":key});self.assertEqual(f.read_text(),original.replace("a-b","a+b"));m.db.close()
