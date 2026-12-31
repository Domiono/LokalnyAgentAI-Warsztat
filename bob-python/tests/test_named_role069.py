import unittest,tempfile,json,hashlib
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,goal_workflow_shape068 as sh
from test_goal_flow068 import NoModel
from named_role_fixture069 import FILES,STEPS,MUTATION,HASH_BYTES
class NamedRole(unittest.TestCase):
 def test_actual_coexistence_restart_current_values(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(str(root/'memory.sqlite'));state=gui.State(Workspace(root),m,NoModel())
   try:
    for i,(q,e) in enumerate(STEPS):
     if i==4:
      m.db.close();m=Memory(str(root/'memory.sqlite'));state=gui.State(Workspace(root),m,NoModel())
     if i==9:(root/'Nowa.png').write_bytes(HASH_BYTES);(root/'Inne.json').write_bytes(MUTATION)
     with patch('research.run',side_effect=AssertionError('network')):a=state.action('chat_send',{'text':q})['answer']
     self.assertIn(e,a,(i,q,a))
     raw=sh.load(state.chat)
     if i==3:
      rows=json.loads(raw)['rows'];self.assertEqual({r['name']:r['steps'] for r in rows},{'kontrola integralnosci':[[0,'hash'],[1,'json'],[2,'glb']],'kontrola grafiki':[[0,'png'],[1,'json'],[2,'glbmeta']]});self.assertTrue(all(sh.verified_shape(r) for r in rows));self.assertNotIn('Logo.png',raw)
     if i in (6,8):self.assertIn('Niczego jeszcze nie odczytałem',a)
     if i==7:self.assertIn('PNG:',a);self.assertNotIn('SHA-256 (',a);self.assertIn('GLB 2.0:',a)
     if i==9:self.assertIn(hashlib.sha256(HASH_BYTES).hexdigest(),a);self.assertIn('Powtórzone klucze w tych samych obiektach JSON: 3',a);self.assertIn('GLB: potwierdzone wymiary',a)
     if i==11:self.assertNotIn('kontrola grafiki',a)
    self.assertEqual({n:(root/n).read_bytes() for n in FILES},{**FILES,'Nowa.png':HASH_BYTES,'Inne.json':MUTATION})
   finally:m.db.close()
 def test_record_scope_name_collision_and_expiry(self):
  p='1'*64;paths=['a.png','b.glb'];spec=[('hash','a.png'),('glb','b.glb')];now=sh.now()
  raw=sh.remember('',p,paths,'paired',spec,now,'kontrola a');self.assertIsNotNone(raw)
  self.assertIsNone(sh.remember(raw,p,paths,'paired',spec,now,'kontrola a'))
  self.assertIsNone(sh.select(raw,p,paths,now));self.assertIsNone(sh.select(raw,'2'*64,paths,now,'kontrola a'));self.assertIsNone(sh.select(raw,p,paths,now+sh.TTL+1,'kontrola a'));self.assertIsNone(sh.select(raw,p,paths[::-1],now,'kontrola a'))
  tampered=json.loads(raw);tampered['rows'][0]['name']='kontrola b';self.assertIsNone(sh.select(json.dumps(tampered),p,paths,now,'kontrola b'))
 def test_explicit_mixed_and_stale_preview(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');state=gui.State(Workspace(root),m,NoModel())
   try:
    def send(q):return state.action('chat_send',{'text':q})['answer']
    for q,e in STEPS[:2]:self.assertIn(e,send(q))
    import goal_flow068 as g
    self.assertEqual(g.interpret('Sprawdź sposobem Kontrola integralności: Nowa.png i Inne.json i ModelB.glb i wyślij').mode,'hold')
    self.assertEqual(g.interpret('Sprawdź sposobem Kontrola integralności: Nowa.png').mode,'hold')
    self.assertIn('Proponuję',send(STEPS[8][0]))
    before=sh.load(state.chat);sh.save(state.chat,sh.forget_named(before,state.chat.project_key(),'kontrola integralnosci',sh.now()))
    with patch('goal_flow068.execute',side_effect=AssertionError('unexpected execution')):
     self.assertIn('Nie potwierdziłem aktualnego',send('Tak, sprawdź'))
   finally:m.db.close()
