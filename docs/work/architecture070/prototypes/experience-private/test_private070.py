"""New synthetic heldout actual ReadPilot + dedicated SQLite key/storage lifecycle.
AES-GCM ephemeral QA protector ONLY. No actual Windows DPAPI/Android key runtime.
"""
import os,sqlite3,tempfile,unittest,io,struct,wave
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from private_experience070 import ProtectedStore,ReadPilotKeys,BANK_PURPOSE,PILOT_PURPOSE
from bank070 import BANK_KEY
from readpilot_experience070 import ReadExperience
from read_pilot070 import ReadPilot,sha
from fixtures070 import files,state
from test_bank070 import other_files

class SyntheticVault:
 def __init__(self):self.key=AESGCM.generate_key(bit_length=256)
 def protect(self,raw):
  n=os.urandom(12);return n+AESGCM(self.key).encrypt(n,raw,b'synthetic-qa-only')
 def unprotect(self,raw):
  try:return AESGCM(self.key).decrypt(raw[:12],raw[12:],b'synthetic-qa-only')
  except Exception as e:raise ValueError('synthetic lost key') from e

class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.home=Path(self.tmp.name);self.root=self.home/'new-project';self.root.mkdir()
  old=files();new=other_files(self.root)
  for n in new:(self.root/n).unlink()
  self.original={'Glos.wav':old['Mono.wav'],'Widok.png':old['Logo.png'],'Rejestr.csv':old['Tabela.csv'],'Echo.wav':new['Stereo.wav'],'Kadr.png':new['Banner.png'],'Wiersze.csv':new['Lista.csv']}
  for n,b in self.original.items():(self.root/n).write_bytes(b)
  self.vault=SyntheticVault();self.private=self.home/'private';self.db=self.home/'legacy.sqlite'
  self.pilot_store=ProtectedStore._qa(self.private,self.vault,purpose=PILOT_PURPOSE);self.assertFalse(self.pilot_store.opt_in(explicit=True,retained_scope=True));self.assertTrue(self.pilot_store.opt_in(explicit=True,retained_scope=False))
  self.key=self.pilot_store.key();self.generation=1;self.events={};self.clock=1000000;self.mono=100
  self.bank=ProtectedStore._qa(self.private,self.vault)
  self.assertEqual(self.bank.status(),'disabled');self.assertFalse(self.bank.opt_in());self.assertTrue(self.bank.opt_in(explicit=True))
  self.open()
  self.mem.add('legacy synthetic task','legacy synthetic lesson');self.legacy=self.mem.db.execute('SELECT * FROM lessons').fetchall()
  self.st.chat.db.execute("INSERT INTO chat_options(name,value) VALUES('legacy-test','preserved')");self.st.chat.db.commit()
 def open(self):
  self.st,self.mem=state(self.root,str(self.db));self.p=ReadPilot(self.st,self.key,enabled=True,now=lambda:self.clock)
  self.e=ReadExperience(self.p,None,host_generation=lambda:self.generation,host_accept=self.accept,enabled=True,now=lambda:self.mono,wall=lambda:self.clock,bank_factory=self.bank.bank)
  self.u=self.e.state
 def accept(self,event,kind,token):
  if kind=='manage':event,id,action=event;wanted=(kind,token,id,action)
  else:wanted=(kind,token)
  return self.events.pop(event,None)==wanted if isinstance(event,str) else False
 def click(self,kind,token,*a):
  e=os.urandom(16).hex();self.events[e]=(kind,token,*a);return e
 def tearDown(self):
  self.assertEqual(self.mem.db.execute('SELECT * FROM lessons').fetchall(),self.legacy)
  self.assertEqual(self.st.chat.db.execute("SELECT value FROM chat_options WHERE name='legacy-test'").fetchone()[0],'preserved')
  self.assertIsNone(self.st.chat.db.execute('SELECT value FROM chat_options WHERE name=?',(BANK_KEY,)).fetchone())
  self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},self.original)
  self.mem.db.close();self.bank.close();self.pilot_store.close();self.tmp.cleanup()
 def prepare(self,i):
  names=('Glos.wav','Widok.png','Rejestr.csv') if i==1 else ('Echo.wav','Kadr.png','Wiersze.csv')
  # New exact heldout metric combination (channels, exact dimensions, columns).
  read=f'Podaj liczbę kanałów {names[0]}, a w {names[1]} rozdzielczość i liczbę kolumn {names[2]}.'
  crit=f'Czy te wyniki spełniają warunki: {names[0]} ma dokładnie 1 kanał i {names[1]} ma dokładnie 400 x 220 i {names[2]} ma dokładnie 2 kolumny?'
  s={'goal_sha':sha(read+'\n'+crit),'project':self.st.chat.project_key(),'outcome':'compare','observations':[{'id':'one','path':names[0],'tool':'wav','metric':'kanały'},{'id':'two','path':names[1],'tool':'png','metric':'wymiary'},{'id':'three','path':names[2],'tool':'csvstructure','metric':'kolumny'}],'criteria':[{'lhs':'one','relation':'=','rhs':{'literal':[1]}},{'lhs':'two','relation':'=','rhs':{'literal':[400,220]}},{'lhs':'three','relation':'=','rhs':{'literal':[2]}}]}
  return self.p.prepare(read,crit,s,list(names),s,explicit_event=True)
 def learn(self):
  q=self.prepare(1);r=self.p.select(q['token'],explicit_selection=True);self.assertEqual(r['status'],'verified')
  m=self.u.offer();self.assertIsNotNone(m);rid=self.u.learn(m['challenge'],self.click('learn',m['challenge']));self.assertIsNotNone(rid);return rid
 def test_01_actual_private_bank_and_holdout(self):
  rid=self.learn();raw=self.bank.db.execute('SELECT value FROM chat_options WHERE name=?',(BANK_KEY,)).fetchone()[0]
  self.assertNotIn('Glos.wav',raw);self.assertNotIn('400 × 220',raw)
  oldbank=self.bank.key();self.assertNotIn(oldbank,(self.private/'experience.sqlite').read_bytes())
  self.mem.db.close();self.bank.close();self.bank=ProtectedStore._qa(self.private,self.vault);self.open()
  self.assertEqual(self.u.list()['rows'][0]['id'],rid)
  q=self.prepare(2);h=self.u.suggest();self.assertIsNotNone(h)
  self.assertTrue(self.u.select(h['challenge'],self.click('select',h['challenge'])))
  self.assertIsNone(self.p.runstore(self.p.pending[1]).load())
  r=self.p.select(q['token'],explicit_selection=True)
  self.assertIn('2 kanał(y)',r['answer']);self.assertIn('600 × 450',r['answer']);self.assertIn('kolumny 2',r['answer'])
  self.assertFalse(r['criterion_met'])
  print('ACTUAL holdout: 1 channel/400x220/2 columns -> separate fresh task 2 channels/600x450/2 columns; private bank only; advisory no dispatch')
 def test_02_lost_key_and_erase_no_resurrection(self):
  rid=self.learn();stale=self.u.bank
  foreign=ProtectedStore._qa(self.private,SyntheticVault())
  try:
   self.assertEqual(foreign.status(),'unavailable');self.assertFalse(foreign.opt_in(explicit=True));self.assertFalse(foreign.erase())
   # Explicit device-memory erase allowed even if decrypt key lost.
   self.assertTrue(foreign.erase(explicit=True));self.assertEqual(foreign.status(),'disabled')
   self.assertTrue(foreign.opt_in(explicit=True))
   with self.assertRaises(ValueError):stale._save(None,{'version':2})
   self.assertEqual(self.u.list()['state'],'unavailable')
   self.assertEqual(self.pilot_store.key(),self.key)
  finally:foreign.close()
  self.bank.close();self.bank=ProtectedStore._qa(self.private,self.vault)
  self.assertEqual(self.bank.status(),'unavailable') # new foreign QA vault
  self.assertFalse(self.bank.opt_in(explicit=True));self.assertTrue(self.bank.erase(explicit=True));self.assertTrue(self.bank.opt_in(explicit=True))
  self.e=ReadExperience(self.p,None,host_generation=lambda:self.generation,host_accept=self.accept,enabled=True,now=lambda:self.mono,wall=lambda:self.clock,bank_factory=self.bank.bank)
  self.assertEqual(self.e.state.list(),{'state':'ready','rows':[]})
 def test_03_exact_stale_source_and_opt_in(self):
  q=self.prepare(1);self.p.select(q['token'],explicit_selection=True);m=self.u.offer();self.assertIsNotNone(m)
  (self.root/'Glos.wav').write_bytes(b'changed')
  self.assertIsNone(self.u.learn(m['challenge'],self.click('learn',m['challenge'])))
  (self.root/'Glos.wav').write_bytes(self.original['Glos.wav'])
  self.assertEqual(self.bank.db.execute('SELECT COUNT(*) FROM chat_options').fetchone()[0],0)
  self.assertFalse(self.pilot_store.erase(explicit=True));self.assertEqual(self.pilot_store.key(),self.key)
  self.assertEqual(ProtectedStore().status(),'disabled')
  if hasattr(os,'symlink') and os.name!='nt':
   link=self.home/'private-alias';link.symlink_to(self.root,target_is_directory=True)
   with self.assertRaises(ValueError):ProtectedStore._qa(link,self.vault)
   self.assertFalse((self.root/'experience.sqlite').exists())
if __name__=='__main__':unittest.main(verbosity=2)
