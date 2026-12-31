import tempfile,json,hashlib,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,goal_flow068 as g,goal_workflow_shape068 as sh,portable_role069 as p
from test_goal_flow068 import NoModel
from named_role_fixture069 import STEPS
from paired_reuse_fixture069 import FILES,MUTATION,HASH_BYTES
CODE='B69-PNG-HASH+JSON-JSON+GLB-GLB'
ASK='Sprawdź kod sposobu '+CODE+': Nowa.png i Inne.json i ModelB.glb'
class PortableRole(unittest.TestCase):
 def test_cross_project_actual_verification_and_local_name(self):
  with tempfile.TemporaryDirectory() as td:
   a=Path(td)/'source';b=Path(td)/'dest';a.mkdir();b.mkdir()
   for n in ('Logo.png','Ustawienia.json','ModelA.glb'):(a/n).write_bytes(FILES[n])
   for n in ('Nowa.png','Inne.json','ModelB.glb'):(b/n).write_bytes(FILES[n])
   m=Memory(str(Path(td)/'memory.sqlite'));sa=gui.State(Workspace(a),m,NoModel())
   try:
    for q,e in STEPS[:2]:self.assertIn(e,sa.action('chat_send',{'text':q})['answer'])
    project=sa.chat.project_key();old=sh.load(sa.chat)
    msg=sa.action('chat_send',{'text':'Pokaż kod sposobu Kontrola integralności'})['answer'];self.assertIn(CODE,msg);self.assertNotIn('Logo.png',msg);self.assertNotIn(project,msg)
    sb=gui.State(Workspace(b),m,NoModel());dest=sb.chat.project_key();self.assertNotEqual(project,dest)
    def send(q):return sb.action('chat_send',{'text':q})['answer']
    self.assertIn('Nie mam takiego',send('Pokaż kod sposobu Kontrola integralności'))
    with patch('goal_flow068.execute',side_effect=AssertionError('preview executes')):
     self.assertIn('Kod sposobu nie jest dowodem',send(ASK));self.assertEqual(sh.load(sb.chat),old)
    (b/'Nowa.png').write_bytes(HASH_BYTES);(b/'Inne.json').write_bytes(MUTATION)
    ans=send('Tak, sprawdź');self.assertIn('3/3 ma odczyt',ans);self.assertIn(hashlib.sha256(HASH_BYTES).hexdigest(),ans);self.assertIn('Powtórzone klucze w tych samych obiektach JSON: 3',ans);self.assertEqual(sh.load(sb.chat),old)
    self.assertIn('Zapamiętałem nazwany sposób',send('Zapamiętaj ten sposób jako Kontrola kopii'))
    rows=sh.records(sh.load(sb.chat),sh.now());self.assertEqual({(r['project'],r['name']) for r in rows},{(project,'kontrola integralnosci'),(dest,'kontrola kopii')})
    self.assertIn(CODE,send('Pokaż kod sposobu Kontrola kopii'))
   finally:m.db.close()
 def test_bad_code_and_unconfirmed_never_read(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   try:
    def send(q):return s.action('chat_send',{'text':q})['answer']
    with patch('goal_flow068.execute',side_effect=AssertionError('unexpected execution')):
     for q in (ASK.replace('PNG-HASH','PNG-GLB'),ASK.replace('JSON-JSON','JSON-SEND'),ASK.replace('Nowa.png i Inne.json','Inne.json i Nowa.png'),ASK+' i usuń pliki',ASK.replace('Nowa.png','token.png'),ASK.replace('Inne.json','Nowa.png'),ASK.replace('B69-','B68-')):
      self.assertEqual(g.interpret(q).mode,'hold');self.assertIn('niczego jeszcze nie odczytałem',send(q).lower())
     self.assertIn('Kod sposobu nie jest dowodem',send(ASK));self.assertIn('nie zapamiętałem',send('Zapamiętaj ten sposób jako Bez dowodu').lower());self.assertEqual(sh.load(s.chat),'')
     self.assertIn('Kod sposobu nie jest dowodem',send(ASK));self.assertIn('Anulowałem',send('Nie'));self.assertEqual(sh.load(s.chat),'')
   finally:m.db.close()
 def test_missing_target_and_failed_evidence(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   try:
    def send(q):return s.action('chat_send',{'text':q})['answer']
    self.assertIn('Kod sposobu nie jest dowodem',send(ASK.replace('Inne.json','Inny.json')))
    with patch('goal_flow068.execute',side_effect=AssertionError('missing target read')):
     self.assertIn('Nie potwierdziłem wszystkich',send('Tak, sprawdź'))
    (root/'ModelB.glb').write_bytes(b'invalid')
    send(ASK);self.assertIn('2/3 ma odczyt',send('Tak, sprawdź'));self.assertIn('Nie zapamiętałem',send('Zapamiętaj ten sposób jako Nieudany'));self.assertEqual(sh.load(s.chat),'')
   finally:m.db.close()
