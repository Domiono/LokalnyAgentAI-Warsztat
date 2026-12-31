import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from test_goal_flow068 import NoModel
import file_choice_memory069 as f
from file_choice_memory_fixture069 import *
class Choice(unittest.TestCase):
 def test_actual_choice_restart_changed_inventory_correction(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).parent.mkdir(exist_ok=True);(root/n).write_bytes(b)
   m=Memory(str(root/'memory.sqlite'));s=State(Workspace(root),m,NoModel())
   try:
    proof={}
    for i,(q,e) in enumerate(STEPS):
     if i==3:
      m.db.close();m=Memory(str(root/'memory.sqlite'));s=State(Workspace(root),m,NoModel())
     if i==6:(root/'c').mkdir();(root/'c/settings.json').write_bytes(b'{}')
     with patch('research.run',side_effect=AssertionError('network')):
      if i==5:a=s.action('chat_send',{'text':q})['answer']
      else:
       with patch.object(Workspace,'read',side_effect=AssertionError('unexpected content read')):a=s.action('chat_send',{'text':q})['answer']
     self.assertIn(e,a,(i,q,a));verify(i,a,f.stored(s.chat),proof)
    self.assertEqual({n:(root/n).read_bytes() for n in FILES},FILES)
   finally:m.db.close()
 def test_bad_scope_expiry_private(self):
  p='1'*64;name='settings.json';choices=['a/settings.json','b/settings.json'];n=1234567890000
  raw=json.dumps({f.key(p,name):[f.finger(choices),2,n]})
  self.assertEqual(f.chosen(raw,p,name,choices,n),2)
  self.assertIsNone(f.chosen(raw,'2'*64,name,choices,n));self.assertIsNone(f.chosen(raw,p,name,choices,n+f.TTL))
  self.assertIsNone(f.chosen(raw,p,name,choices+['c/settings.json'],n));self.assertFalse(f.valid(name,['a/settings.json','secret/settings.json']))
  self.assertIsNone(f.request('Wybierz zapamietany plik i uruchom'))
