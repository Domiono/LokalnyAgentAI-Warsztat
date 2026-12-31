import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from test_goal_flow068 import NoModel
import composite_key069 as k
from composite_key_fixture069 import *
class CompositeKey(unittest.TestCase):
 def test_actual_scope_restart_different_file_and_correction(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(str(root/'memory.sqlite'));s=State(Workspace(root),m,NoModel())
   try:
    proof={}
    for i,(q,e) in enumerate(STEPS):
     if i==2:
      (root/'orders.csv').write_bytes(FIXED);m.db.close();m=Memory(str(root/'memory.sqlite'));s=State(Workspace(root),m,NoModel())
     with patch('research.run',side_effect=AssertionError('network')):a=s.action('chat_send',{'text':q})['answer']
     self.assertIn(e,a,(i,q,a));verify(i,a,k.stored(s.chat),proof)
    self.assertEqual((root/'orders.csv').read_bytes(),FIXED);self.assertEqual((root/'later.csv').read_bytes(),FILES['later.csv'])
   finally:m.db.close()
 def test_heldout_and_guards(self):
  p='1'*64;cmd=k.request('Zapamiętaj klucz złożony w invoice.csv: tenant i serial')
  s='tenant;serial;name\nx;y;a\nx;z;b\ny;y;c\n'
  a,raw=k.apply('{}',p,cmd,s);self.assertIn(': ZGODNE.',a)
  self.assertEqual(k.apply(raw,'2'*64,('check','invoice.csv',None,None),s),(k.MISSING,None))
  for rows,e in [('tenant;serial;name\nx;y;a\nx;y;b\n',': NIEZGODNE.'),('tenant;serial;name\n;y;a\n','puste składniki 1'),('tenant;serial;name\nx;y\n','zły układ 1'),('tenant;serial;name\n',': NIEPOTWIERDZONE.'),('tenant;serial;name\n"x;z";y;a\nx;"z;y";b\n',': ZGODNE.')]:
   self.assertIn(e,k.apply(raw,p,('check','invoice.csv',None,None),rows)[0])
  for bad in ['tenant;tenant;serial\nx;y;z\n','other;serial\nx;y\n','tenant;serial\n"x;y\n','tenant;serial\npassword=secret;test\n']:
   with self.assertRaises(ValueError):k.report(bad,['serial','tenant'])
