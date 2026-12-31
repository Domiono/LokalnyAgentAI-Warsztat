"""Actual State/user goal, real PNG bytes, receipt and source preservation."""
import tempfile,unittest,os,json,subprocess,sys
from pathlib import Path
from unittest.mock import patch
import gui,derived_goal068 as d,artifact_receipt068 as receipt,resize_png055
from agent import Workspace,Memory
from material_jobs import png_bytes
from image_palette055 import decode_opaque
RAW=png_bytes(128,64,bytes([255,0,0]*64+[0,30,255]*64)*64,3)
Q='Sprawdź wymiary grafika.png, a potem przygotuj mniejszą kopię do 64 px jako mini.png.'
class NoModel:
 def complete(self,*arg):raise AssertionError('No model authority')
class Derived(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);(self.root/'grafika.png').write_bytes(RAW);self.mem=Memory(':memory:');self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):
  with patch('research.run',side_effect=AssertionError('no network')),patch('public_web.read',side_effect=AssertionError('no network'),create=True):return self.state.action('chat_send',{'text':q})['answer']
 def row(self):return receipt.load(receipt.ChatStore(self.state.chat))
 def check(self,name):
  b=(self.root/name).read_bytes();self.assertEqual(decode_opaque(b)[:2],(64,32));self.assertEqual(b,resize_png055.resize(RAW,64)[0]);self.assertEqual((self.root/'grafika.png').read_bytes(),RAW);return b
 def test_natural_goals_actual_outputs_and_old_route(self):
  for q,name in [(Q,'mini.png'),('Chcę najpierw sprawdzić obraz grafika.png, potem zmniejszyć go do 64 pikseli i zapisać osobno jako druga.png.','druga.png'),('Obejrzyj grafika.png pod kątem rozmiaru i zrób kopię trzecia.png o dłuższym boku 64 px.','trzecia.png')]:
   with self.subTest(q=q):
    out=self.send(q);self.assertIn('Odczyt PNG grafika.png: 128 × 64',out);self.assertIn('Zapisano nową kopię PNG '+name,out);raw=self.check(name);r=self.row();self.assertEqual(r['phase'],'verified');self.assertEqual(r['spec']['output_sha'],d.digest(raw))
  self.assertIsNone(d.request('Zmniejsz obraz w pliku grafika.png do 32 px'))
 def test_no_overwrite_preflight_before_content(self):
  (self.root/'MINI.png').write_bytes(b'existing')
  with patch.object(d,'read',side_effect=AssertionError('before collision no read')):self.assertEqual(self.send(Q),d.COLLISION)
  self.assertEqual((self.root/'MINI.png').read_bytes(),b'existing');self.assertIsNone(self.row());self.assertEqual((self.root/'grafika.png').read_bytes(),RAW)
 def test_bad_source_and_source_drift_before_write(self):
  (self.root/'grafika.png').write_bytes(b'bad');self.assertIn('Nie przygotowałem kopii',self.send(Q));self.assertFalse((self.root/'mini.png').exists());self.assertIsNone(self.row());(self.root/'grafika.png').write_bytes(RAW)
  original=resize_png055.resize
  def drift(*a):
   result=original(*a);(self.root/'grafika.png').write_bytes(RAW+b'changed');return result
  with patch.object(resize_png055,'resize',side_effect=drift):self.assertIn('Nie przygotowałem kopii',self.send(Q))
  self.assertFalse((self.root/'mini.png').exists());self.assertIsNone(self.row())
 def test_crash_after_publication_recovery_observes_no_rewrite(self):
  with patch.object(receipt,'verify',side_effect=SystemExit('simulated exit after atomic publication')):
   with self.assertRaises(SystemExit):self.send(Q)
  b=self.check('mini.png');self.assertEqual(self.row()['phase'],'writing')
  with patch.object(d,'publish',side_effect=AssertionError('never replay')),patch.object(resize_png055,'resize',side_effect=AssertionError('never regenerate')):
   out=self.send('Sprawdź zapis kopii');self.assertIn('Sprawdziłem istniejącą kopię mini.png',out);self.assertIn('nie dowodzi kto utworzył plik',out)
  self.assertEqual(self.row()['phase'],'verified');self.assertTrue(self.row()['recovered']);self.assertEqual((self.root/'mini.png').read_bytes(),b)
 def test_write_uncertain_missing_never_replayed_then_discard(self):
  with patch.object(d,'publish',side_effect=OSError('simulated storage error')):self.assertIn('Nie potwierdziłem zapisu',self.send(Q))
  self.assertEqual(self.row()['phase'],'writing');self.assertFalse((self.root/'mini.png').exists())
  with patch.object(d,'publish',side_effect=AssertionError('never replay')):self.assertIn('Nie potwierdziłem zapisu',self.send('Wznów zapis kopii'))
  self.assertEqual(self.row()['phase'],'blocked');self.assertIn('Odrzuciłem tylko lokalny zapis',self.send('Odrzuć zapis kopii'));self.assertIsNone(self.row());self.assertFalse((self.root/'mini.png').exists())
 def test_tampered_output_never_deleted_or_rewritten(self):
  self.send(Q);(self.root/'mini.png').write_bytes(b'tampered')
  with patch.object(d,'publish',side_effect=AssertionError('never replay')):self.assertIn('Nie potwierdziłem zapisu',self.send('Sprawdź zapis kopii'))
  self.assertEqual(self.row()['phase'],'blocked');self.assertEqual((self.root/'mini.png').read_bytes(),b'tampered')
 def test_mixed_and_missing_output_held_before_any_read(self):
  qs=[Q+' Wyślij na GitHub.', 'Sprawdź grafika.png, potem zmniejsz do 64 px.', 'Sprawdź grafika.png, potem zmniejsz do 64 px jako grafika.png.', 'Sprawdź grafika.png, potem zmniejsz do 64 px jako mini.png i napisz bajkę', 'Sprawdź grafika.png, potem zmniejsz o 64 px jako mini.png.', 'Sprawdź wymiary grafika.png, potem zmniejsz do 64 px jako mini.png i zaszyfruj ją', 'Sprawdź grafika.png, potem zmniejsz do 64 px i zaszyfruj jako mini.png', 'Sprawdź grafika.png, potem zmniejsz do 64 px jako mini.png i wykonaj dodatkową rzecz']
  with patch.object(d,'read',side_effect=AssertionError('no scope read')):
   for q in qs:self.assertIn('Nie rozpocząłem tworzenia kopii',self.send(q),q)
  self.assertIsNone(self.row());self.assertEqual(list(self.root.iterdir()),[self.root/'grafika.png'])
 def test_cancel_before_write_and_actual_partial_failure(self):
  import research_stop059
  events=[]
  with research_stop059.observe(events.append,lambda:True),patch.object(d,'read',side_effect=AssertionError('cancel before read')):
   self.assertIn('Przerwałem plan przed odczytem',self.send(Q))
  self.assertFalse((self.root/'mini.png').exists());self.assertIsNone(self.row())
  self.assertIn('Wcześniejszy potwierdzony odczyt grafika.png: 128 × 64',self.send(Q.replace('64 px','128 px')))
  self.assertFalse((self.root/'mini.png').exists())
 def test_status_and_capability_no_write(self):
  with patch.object(d,'publish',side_effect=OSError('storage unavailable')):self.assertIn('Nie potwierdziłem zapisu',self.send(Q))
  with patch.object(d,'publish',side_effect=AssertionError('status never writes')),patch.object(d,'read',side_effect=AssertionError('status never reads')):
   out=self.send('I jak idzie?');self.assertIn('Zapis kopii pozostał niepotwierdzony',out);self.assertIn('Nie wykonuję pracy w tle',out)
  self.assertFalse((self.root/'mini.png').exists())
  self.assertFalse(d.request('Czy potrafisz sprawdzić wymiary grafika.png, potem zmniejszyć do 64 px jako mini.png?'))
 def test_actual_process_exit_after_publish_and_persistent_receipt(self):
  # Real process death after exclusive publication before receipt verification.
  db=self.root/'memory.sqlite';script='''import sys,os,gui,derived_goal068 as d,artifact_receipt068 as receipt\nfrom agent import Workspace,Memory\nclass N:\n def complete(self,*a):raise AssertionError\ns=gui.State(Workspace(sys.argv[1]),Memory(sys.argv[2]),N())\nreceipt.verify=lambda *a,**k:os._exit(73)\ns.action("chat_send",{"text":sys.argv[3]})'''
  proc=subprocess.run([sys.executable,'-c',script,str(self.root),str(db),Q],cwd=Path(__file__).resolve().parents[1],timeout=30);self.assertEqual(proc.returncode,73);raw=self.check('mini.png');self.mem.db.close();self.mem=Memory(str(db));self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  with patch.object(d,'publish',side_effect=AssertionError('never replay')):self.assertIn('Sprawdziłem istniejącą kopię',self.send('Sprawdź zapis kopii'))
  self.assertEqual(self.row()['phase'],'verified');self.assertEqual((self.root/'mini.png').read_bytes(),raw)
