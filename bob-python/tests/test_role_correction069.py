import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,goal_workflow_shape068 as sh
from test_goal_flow068 import NoModel
from role_correction_fixture069 import FILES,STEPS,MUTATION,HASH_BYTES,verify
class RoleCorrection(unittest.TestCase):
 def test_actual_named_method_corrected_without_other_changes(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(str(root/'memory.sqlite'));state=gui.State(Workspace(root),m,NoModel())
   try:
    proof={}
    for i,(q,e) in enumerate(STEPS):
     if i==8:
      m.db.close();m=Memory(str(root/'memory.sqlite'));state=gui.State(Workspace(root),m,NoModel())
     if i==9:(root/'Inne.json').write_bytes(MUTATION)
     with patch('research.run',side_effect=AssertionError('network')):a=state.action('chat_send',{'text':q})['answer']
     self.assertIn(e,a,(i,q,a))
     cp=m.db.execute("SELECT value FROM chat_options WHERE name='local_goal_checkpoint068'").fetchone()
     verify(i,a,sh.load(state.chat),cp[0] if cp else None,proof)
    self.assertEqual({n:(root/n).read_bytes() for n in FILES},{**FILES,'Inne.json':MUTATION})
   finally:m.db.close()
 def test_bad_scope_existing_record_unchanged(self):
  p='1'*64;paths=['a.png','b.glb'];spec=[('hash','a.png'),('glb','b.glb')];new=[('png','a.png'),('glb','b.glb')];now=sh.now()
  raw=sh.remember('',p,paths,'paired',spec,now,'kontrola a')
  for args in [(p,paths,'paired',new,now,'obca'),('2'*64,paths,'paired',new,now,'kontrola a'),(p,paths[::-1],'paired',new,now,'kontrola a'),(p,paths,'paired',new,now+sh.TTL+1,'kontrola a'),(p,paths,'metadata',new,now,'kontrola a')]:
   self.assertIsNone(sh.replace_named(raw,*args))
  self.assertEqual(sh.replace_named(raw,p,paths,'paired',spec,now,'kontrola a'),raw)
 def test_ordinary_intervening_turn_not_authority(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');state=gui.State(Workspace(root),m,NoModel())
   try:
    def send(q):return state.action('chat_send',{'text':q})['answer']
    for q,e in STEPS[:4]:self.assertIn(e,send(q))
    raw=sh.load(state.chat)
    self.assertIn('3/3 ma odczyt',send(STEPS[6][0]))
    send('Pokaż nazwane sposoby sprawdzania')
    self.assertIn('Nie zapamiętałem',send(STEPS[7][0]));self.assertEqual(raw,sh.load(state.chat))
   finally:m.db.close()
