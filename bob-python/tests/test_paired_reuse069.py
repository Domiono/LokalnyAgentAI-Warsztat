"""Actual completed heterogeneous plan -> path-free role lesson -> fresh verified replay."""
import tempfile,json,hashlib,unittest
from pathlib import Path
from contextlib import ExitStack
from unittest.mock import patch
import gui,goal_flow068 as g,goal_workflow_shape068 as sh,natural_read_plan066 as legacy
from agent import Workspace,Memory
from test_goal_flow068 import NoModel,FILES as BASE
from glb_preview_fixture060 import FILES as GOOD
Q='Podaj skrót kryptograficzny Logo.png, liczbę powtórzonych kluczy Ustawienia.json oraz wymiary siatki ModelA.glb.'
NEW='Sprawdź tak samo Nowa.png i Inne.json i ModelB.glb'
LEARN='Zapamiętaj ten sposób';YES='Tak, sprawdź'
FILES={'Logo.png':BASE['Obraz.png'],'Ustawienia.json':b'{"a":1,"a":2}','ModelA.glb':GOOD['model.glb'],'Nowa.png':BASE['Obraz.png'],'Inne.json':b'{"b":1,"b":2}','ModelB.glb':GOOD['model.glb']}
MUTATION=b'{"b":1,"b":2,"b":3,"b":4}'
class ReuseTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.m=Memory(':memory:');self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):self.m.db.close();self.tmp.cleanup()
 def send(self,q):
  with patch('research.run',side_effect=AssertionError('unexpected network')):return self.state.action('chat_send',{'text':q})['answer']
 def lesson(self):
  a=self.send(Q);self.assertIn('3/3 ma odczyt',a);self.assertIn('SHA-256 (',a);self.assertIn('Powtórzone klucze',a);self.assertIn('GLB: potwierdzone wymiary',a)
  self.assertIn('Zapamiętałem sprawdzony sposób',self.send(LEARN));raw=sh.load(self.state.chat);row=json.loads(raw)['rows'][0];self.assertEqual(row['mode'],'paired');self.assertEqual(row['steps'],[[0,'hash'],[1,'json'],[2,'glb']]);self.assertEqual(row['schema'],sh.PAIRED_SCHEMA);self.assertTrue(sh.verified_shape(row));self.assertNotIn('Logo.png',raw);self.assertNotIn('ModelA.glb',raw);self.assertNotIn(hashlib.sha256(FILES['Logo.png']).hexdigest(),raw);return raw
 def no_reads(self,stack):
  for mod in (legacy.artifact.file_hash055,legacy.artifact.json_keys052,legacy.artifact.glb_bounds059,legacy.artifact.glb_summary053,legacy.artifact.png_info052):stack.enter_context(patch.object(mod,'run',side_effect=AssertionError('unexpected read')))
 def test_actual_new_roles_current_data_and_no_generic_substitution(self):
  raw=self.lesson();self.state=gui.State(Workspace(self.root),self.m,NoModel())
  with ExitStack() as stack:
   self.no_reads(stack);a=self.send(NEW);self.assertIn('Proponuję sprawdzony wcześniej sposób',a);self.assertIn('Niczego jeszcze nie odczytałem',a);self.assertNotIn('SHA-256 (',a)
  # Hash tool observes bytes, not image metadata; change both new source values after preview.
  (self.root/'Nowa.png').write_bytes(b'synthetic-current-new-bytes');(self.root/'Inne.json').write_bytes(MUTATION)
  with patch.object(legacy.artifact.file_hash055,'run',wraps=legacy.artifact.file_hash055.run) as h,patch.object(legacy.artifact.json_keys052,'run',wraps=legacy.artifact.json_keys052.run) as j,patch.object(legacy.artifact.glb_bounds059,'run',wraps=legacy.artifact.glb_bounds059.run) as dim,patch.object(legacy.artifact.glb_summary053,'run',side_effect=AssertionError('extra metadata')),patch.object(legacy.artifact.png_info052,'run',side_effect=AssertionError('extra image read')):
   a=self.send(YES);self.assertIn('3/3 ma odczyt',a);self.assertIn(hashlib.sha256(b'synthetic-current-new-bytes').hexdigest(),a);self.assertIn('Powtórzone klucze w tych samych obiektach JSON: 3',a);self.assertNotIn('Logo.png',a)
   self.assertEqual(h.call_args.args[1:],('Nowa.png',None));self.assertEqual(j.call_args.args[1],'Inne.json');self.assertEqual(dim.call_args.args[1],'ModelB.glb')
  self.assertEqual(sh.load(self.state.chat),raw)
  with ExitStack() as stack:self.no_reads(stack);self.assertIn('z czasu wcześniejszego odczytu',self.send('Wznów plan'))
 def test_order_count_project_expiry_corrupt_and_stale(self):
  raw=self.lesson();project=self.state.chat.project_key()
  self.assertIsNone(sh.select(raw,'0'*64,['Nowa.png','Inne.json','ModelB.glb'],sh.now()))
  self.assertIsNone(sh.select(raw,project,['Nowa.png','Inne.json','ModelB.glb'],sh.now()+sh.TTL+1))
  with ExitStack() as stack:
   self.no_reads(stack)
   for q in ['Sprawdź tak samo ModelB.glb i Inne.json i Nowa.png','Sprawdź tak samo Nowa.png i Inne.json','Sprawdź tak samo Nowa.png i ModelB.glb i Inne.json']:
    self.assertIn('Nie mam sprawdzonego sposobu',self.send(q))
   self.assertIn('Proponuję',self.send(NEW));broken=json.loads(raw);broken['rows'][0]['steps'][0][1]='png';sh.save(self.state.chat,json.dumps(broken));self.assertIn('Nie potwierdziłem aktualnego',self.send(YES))
   self.assertIn('Nie mam sprawdzonego sposobu',self.send(NEW))
   sh.save(self.state.chat,raw);self.assertIn('Proponuję',self.send(NEW));sh.save(self.state.chat,sh.forget(raw,project,sh.now()));self.assertIn('Nie potwierdziłem aktualnego',self.send(YES))
 def test_changed_definition_after_preflight_protects_all(self):
  raw=self.lesson();self.assertIn('Proponuję',self.send(NEW));original=g.preflight
  def changed(*args,**kwargs):
   result=original(*args,**kwargs);sh.save(self.state.chat,sh.forget(raw,self.state.chat.project_key(),sh.now()));return result
  with ExitStack() as stack:
   self.no_reads(stack);stack.enter_context(patch.object(g,'preflight',side_effect=changed));self.assertIn('Nie potwierdziłem aktualnego',self.send(YES))
 def test_failed_or_nonadjacent_no_learning_and_legacy_replacement_explicit(self):
  (self.root/'ModelA.glb').write_bytes(b'bad');self.assertIn('2/3 ma odczyt',self.send(Q));self.assertIn('Nie zapamiętałem sposobu',self.send(LEARN));self.assertEqual(sh.load(self.state.chat),'')
  self.send('Odrzuć lokalny plan');(self.root/'ModelA.glb').write_bytes(FILES['ModelA.glb']);self.assertIn('3/3 ma odczyt',self.send(Q));self.send('Przelicz 72 km/h na m/s');self.assertIn('Nie zapamiętałem sposobu',self.send(LEARN));self.assertEqual(sh.load(self.state.chat),'')
  self.assertIn('4/4 ma odczyt',self.send('Sprawdź pliki Logo.png i Ustawienia.json i ModelA.glb'));self.assertIn('Zapamiętałem sprawdzony sposób',self.send(LEARN));self.assertEqual(json.loads(sh.load(self.state.chat))['rows'][0]['mode'],'health')
  self.assertIn('3/3 ma odczyt',self.send(Q));self.assertIn('Zastąpiłem wcześniejszy sposób',self.send(LEARN));self.assertEqual(json.loads(sh.load(self.state.chat))['rows'][0]['mode'],'paired')
  self.assertIn('Zapomniałem zapamiętane sposoby',self.send('Zapomnij sposób sprawdzania'));self.assertEqual(json.loads(sh.load(self.state.chat))['rows'],[])
 def test_invalid_roles_expected_hash_and_old_rows(self):
  project=self.state.chat.project_key();paths=['Logo.png','Ustawienia.json','ModelA.glb'];now=sh.now()
  for spec in [[('hash',paths[0]),('json',paths[1])],[('hash',paths[0]),('json',paths[1]),('glb',paths[2]),('glbmeta',paths[2])],[('hash',paths[0]),('hash',paths[1]),('hash',paths[2])],[('glb',paths[0]),('json',paths[1]),('glb',paths[2])]]:self.assertIsNone(sh.remember('',project,paths,'paired',spec,now))
  self.assertIsNone(sh.remember('',project,paths,'hash',[('hash',p) for p in paths],now))
  old=sh.remember('',project,['a.png','b.wav'],'health',[('png','a.png'),('wav','b.wav')],now);self.assertIsNotNone(old)
  stored=sh.remember(old,project,paths,'paired',[('hash',paths[0]),('json',paths[1]),('glb',paths[2])],now);self.assertEqual(len(sh.records(stored,now)),2);self.assertEqual(sh.select(stored,project,['x.png','y.wav'],now)['mode'],'health')
