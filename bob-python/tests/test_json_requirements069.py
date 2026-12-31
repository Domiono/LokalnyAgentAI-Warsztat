import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from test_goal_flow068 import NoModel
import json_requirements069 as j
from json_requirements_fixture069 import *
class JsonRequirements(unittest.TestCase):
 def test_actual_scope_restart_different_file_and_correction(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(str(root/'memory.sqlite'));s=State(Workspace(root),m,NoModel())
   try:
    proof={}
    for i,(q,e) in enumerate(STEPS):
     if i==4:
      (root/'config.json').write_bytes(FIXED);m.db.close();m=Memory(str(root/'memory.sqlite'));s=State(Workspace(root),m,NoModel())
     with patch('research.run',side_effect=AssertionError('network')):a=s.action('chat_send',{'text':q})['answer']
     self.assertIn(e,a,(i,q,a));verify(i,a,j.stored(s.chat),proof)
    self.assertEqual((root/'config.json').read_bytes(),FIXED);self.assertEqual((root/'new.json').read_bytes(),FILES['new.json'])
   finally:m.db.close()
 def test_bad_json_conflict_private_and_scope(self):
  p='1'*64;source='{"limit":1}';cmd=j.request(STEPS[0][0]);a,raw=j.apply('{}',p,cmd,source)
  self.assertIn('1/1 zgodnych',a)
  self.assertEqual(j.apply(raw,'2'*64,j.request(STEPS[4][0]),source),(j.MISSING,None))
  for bad in ['{"limit":1,"limit":2}','[1,2]', '{"password":"SECRET"}']:
   with self.assertRaises((ValueError,TypeError)):j.apply(raw,p,cmd,bad)
  with self.assertRaises(ValueError):j.apply(raw,p,('save','config.json','api_key','string'),source)
  a,updated=j.apply(raw,p,j.request(STEPS[5][0]),'{"limit":"x"}','{"limit":2}');self.assertIn('nie są aktualnie spełnione',a);self.assertIsNone(updated)
 def test_heldout_key_type_and_absent(self):
  p='1'*64;source='{"size":true,"items":[],"options":{},"empty":null}';raw='{}'
  for field,t,e in [('size','number','0/1'),('items','array','1/2'),('options','object','2/3'),('empty','null','3/4'),('optional','absent','4/5')]:
   a,raw=j.apply(raw,p,('save','other.json',field,t),source);self.assertIn(e+' zgodnych',a)
  a,_=j.apply(raw,p,('check','other.json',None,None),'{"size":10,"items":[],"options":{},"empty":null}');self.assertIn('5/5 zgodnych',a)
