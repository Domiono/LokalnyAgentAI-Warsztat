import unittest,tempfile
from pathlib import Path
import gui,learning_report056 as l
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class LearningReport(unittest.TestCase):
 def test_verified_and_manual(self):
  r=l.report([('Materiał PBR brick','Cztery mapy materiału 256.',{'result':'success'}),('Ręczny','Nie potwierdzono',None),('password=fixture','test',{'result':'success'})],'pbr')
  self.assertIn('maks. 50): 1.',r);self.assertIn('bez potwierdzonego wyniku: 1',r);self.assertIn('Dopasowane doświadczenia: 1',r);self.assertNotIn('password=fixture',r);self.assertNotIn('Nie potwierdzono',r)
 def test_actual_local_storage(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);db=root/'test.sqlite';m=Memory(str(db))
   m.add_verified('Materiał PBR brick','Cztery mapy materiału 256.',{'result':'success','source':'synthetic QA'})
   m.add('Ręczny','Niezweryfikowane');m.db.close()
   m=Memory(str(db));s=gui.State(Workspace(root),m,NoModel())
   self.assertIn('Dopasowane doświadczenia: 1',s.action('chat_send',{'text':'Pokaż doświadczenia związane z PBR'})['answer'])
   self.assertIn('Nie mam pasujących',s.action('chat_send',{'text':'Pokaż doświadczenia o samochodach'})['answer']);m.db.close()
