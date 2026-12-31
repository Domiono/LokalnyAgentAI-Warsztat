"""Actual contextual follow-up on verified prior PNG; no source/target guesses."""
import tempfile,unittest,os,subprocess,sys
from pathlib import Path
from unittest.mock import patch
import gui,derived_goal068 as d,derived_follow068 as f,artifact_receipt068 as receipt,resize_png055
from agent import Workspace,Memory
from material_jobs import png_bytes
from image_palette055 import decode_opaque
RAW=png_bytes(256,128,bytes([255,0,0]*128+[0,30,255]*128)*128,3)
Q='Sprawdź wymiary grafika.png, potem zmniejsz do 128 px jako mini.png.'
class NoModel:
 def complete(self,*arg):raise AssertionError('No model authority')
class Follow(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);(self.root/'grafika.png').write_bytes(RAW);self.mem=Memory(':memory:');self.state=gui.State(Workspace(self.root),self.mem,NoModel());self.assertIn('Zapisano nową kopię PNG mini.png',self.send(Q));self.parent=(self.root/'mini.png').read_bytes()
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):
  with patch('research.run',side_effect=AssertionError('no network')),patch('public_web.read',side_effect=AssertionError('no network'),create=True):return self.state.action('chat_send',{'text':q})['answer']
 def row(self):return receipt.load(receipt.ChatStore(self.state.chat))
 def check(self,name,size,source):
  raw=(self.root/name).read_bytes();self.assertEqual(raw,resize_png055.resize(source,size)[0]);self.assertEqual(decode_opaque(raw)[:2],(size,size//2));self.assertEqual((self.root/'mini.png').read_bytes(),self.parent);self.assertEqual((self.root/'grafika.png').read_bytes(),RAW);return raw
 def test_relative_proposal_confirm_and_next_explicit_chain(self):
  a=self.send('Teraz zejdź do połowy rozmiaru');self.assertIn('Proponuję nowy plik mini_64px.png',a);self.assertFalse((self.root/'mini_64px.png').exists());self.assertEqual(self.row()['spec']['output'],'mini.png')
  a=self.send('Tak');self.assertIn('Zapisano nową kopię PNG mini_64px.png',a);small=self.check('mini_64px.png',64,self.parent);self.assertEqual(self.row()['spec']['source_sha'],d.digest(self.parent))
  a=self.send('Teraz zmniejsz go o połowę jako najmniejsza.png');self.assertIn('Zapisano nową kopię PNG najmniejsza.png',a);self.check('najmniejsza.png',32,small);self.assertEqual(self.row()['spec']['source_sha'],d.digest(small))
  with patch.object(d,'publish',side_effect=AssertionError('no rewrite')):self.assertIn('Sprawdziłem istniejącą kopię najmniejsza.png',self.send('Sprawdź zapis kopii'))
 def test_explicit_name_no_extra_confirmation(self):
  a=self.send('Teraz zmniejsz do 64 px jako druga.png');self.assertIn('Zapisano nową kopię PNG druga.png',a);self.check('druga.png',64,self.parent)
 def test_collision_at_proposal_and_after_approval_never_overwrite(self):
  (self.root/'MINI_64px.png').write_bytes(b'existing');a=self.send('Zmniejsz go o połowę');self.assertIn('mini_64px_2.png',a);(self.root/'mini_64px_2.png').write_bytes(b'existing2')
  a=self.send('tak');self.assertIn('mini_64px_3.png',a);self.assertFalse((self.root/'mini_64px_3.png').exists());self.assertEqual((self.root/'mini_64px_2.png').read_bytes(),b'existing2')
  self.assertIn('Zapisano nową kopię PNG mini_64px_3.png',self.send('tak'));self.check('mini_64px_3.png',64,self.parent)
 def test_tampered_parent_or_drift_after_proposal_held(self):
  self.send('Teraz zejdź do połowy rozmiaru');(self.root/'mini.png').write_bytes(b'changed')
  with patch.object(d,'publish',side_effect=AssertionError('never write from stale parent')):self.assertIn('Nie potwierdziłem ostatniej kopii',self.send('tak'))
  self.assertFalse((self.root/'mini_64px.png').exists());self.assertEqual((self.root/'mini.png').read_bytes(),b'changed')
 def test_unknown_extra_action_no_followup_write(self):
  for q in ('teraz zejdź do połowy rozmiaru i wyślij na GitHub','teraz zmniejsz do 64 px jako grafika.png i zaszyfruj','teraz zejdź do połowy rozmiaru w bajtach'):
   self.assertIsNone(f.parse(q))
  with patch.object(d,'publish',side_effect=AssertionError('mixed follow-up')):self.assertIn('Nie potwierdziłem ostatniej kopii',self.send('Teraz zejdź do połowy rozmiaru i wyślij na GitHub'))
  self.assertFalse((self.root/'mini_64px.png').exists())
  self.assertIn('Nie nadpisałem istniejącego pliku',self.send('Teraz zmniejsz do 64 px jako grafika.png'));self.assertEqual((self.root/'grafika.png').read_bytes(),RAW)
 def test_crash_after_followup_publication_recovery(self):
  self.send('Teraz zejdź do połowy rozmiaru')
  with patch.object(receipt,'verify',side_effect=SystemExit('after publish')):
   with self.assertRaises(SystemExit):self.send('tak')
  out=self.check('mini_64px.png',64,self.parent);self.assertEqual(self.row()['phase'],'writing')
  with patch.object(d,'publish',side_effect=AssertionError('never replay')):self.assertIn('Sprawdziłem istniejącą kopię mini_64px.png',self.send('Sprawdź zapis kopii'))
  self.assertEqual(self.row()['phase'],'verified');self.assertEqual((self.root/'mini_64px.png').read_bytes(),out)

 def test_cancel_proposal_retains_last_verified_context(self):
  self.send('Teraz zejdź do połowy rozmiaru');self.assertIn('Anulowałem propozycję',self.send('nie'));self.assertFalse((self.root/'mini_64px.png').exists())
  self.assertIn('Zapisano nową kopię PNG nowa.png',self.send('Teraz zmniejsz do 64 px jako nowa.png'));self.check('nowa.png',64,self.parent)
 def test_project_change_no_context_read_and_clear_forgets_proof(self):
  self.send('Teraz zmniejsz do 64 px jako druga.png');before=self.row();self.assertTrue(f.load_proofs(self.state.chat));other=self.root/'other';other.mkdir();self.state.w=Workspace(other)
  with patch.object(d,'read',side_effect=AssertionError('wrong project read')):self.assertIn('Nie potwierdziłem ostatniej kopii',self.send('Teraz zejdź do połowy rozmiaru'))
  self.assertFalse(any(other.iterdir()));self.state.w=Workspace(self.root);self.state.chat.clear();self.assertEqual(f.load_proofs(self.state.chat),[]);self.assertEqual(self.row(),before)
  with patch.object(d,'read',side_effect=AssertionError('history cleared')):self.assertIn('Nie mam potwierdzonego zapisu',self.send('Sprawdź zapis kopii'))
  self.assertTrue((self.root/'druga.png').exists())
 def test_prospective_records_do_not_evict_other_same_parent_claim(self):
  parent=self.row()['spec'];raw='Teraz zmniejsz do 64 px jako first.png';g=d.Goal(parent['output'],'first.png',64);plan=d.plan_for(self.state.chat,raw,g);first={'plan_sha':plan['plan_sha'],'goal_sha':plan['goal_sha'],'parent':parent,'approval_sha':'','proposed':'','output':'first.png'}
  raw2='Teraz zmniejsz do 64 px jako second.png';g2=d.Goal(parent['output'],'second.png',64);plan2=d.plan_for(self.state.chat,raw2,g2);second={'plan_sha':plan2['plan_sha'],'goal_sha':plan2['goal_sha'],'parent':parent,'approval_sha':'','proposed':'','output':'second.png'}
  f.remember(self.state.chat,first);f.remember(self.state.chat,second);self.assertEqual({x['plan_sha'] for x in f.load_proofs(self.state.chat)},{first['plan_sha'],second['plan_sha']});self.assertEqual(self.row()['spec'],parent)
 def test_actual_process_exit_after_followup_historical_proof(self):
  db=self.root/'persistent-follow.sqlite';script="""import sys,os,gui,artifact_receipt068 as receipt
from agent import Workspace,Memory
class N:
 def complete(self,*a):raise AssertionError
s=gui.State(Workspace(sys.argv[1]),Memory(sys.argv[2]),N())
assert 'Zapisano nową kopię PNG base.png' in s.action('chat_send',{'text':'Sprawdź grafika.png, potem zmniejsz do 128 px jako base.png.'})['answer']
assert 'Proponuję nowy plik base_64px.png' in s.action('chat_send',{'text':'Teraz zejdź do połowy rozmiaru'})['answer']
receipt.verify=lambda *a,**k:os._exit(74)
s.action('chat_send',{'text':'tak'})"""
  proc=subprocess.run([sys.executable,'-c',script,str(self.root),str(db)],cwd=Path(__file__).resolve().parents[1],timeout=30);self.assertEqual(proc.returncode,74);out=(self.root/'base_64px.png').read_bytes();self.assertEqual(decode_opaque(out)[:2],(64,32));self.mem.db.close();self.mem=Memory(str(db));self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  with patch.object(d,'publish',side_effect=AssertionError('never replay')):self.assertIn('Sprawdziłem istniejącą kopię base_64px.png',self.send('Sprawdź zapis kopii'))
  self.assertEqual(self.row()['phase'],'verified');self.assertEqual((self.root/'base_64px.png').read_bytes(),out)
