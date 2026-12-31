"""Actual shared ReadPilot + current legacy State/SQLite + scoped authenticated methods.
New synthetic project, no model, no network, no user data.
"""
import json,os,tempfile,unittest,io,struct,wave
from pathlib import Path
import controller070 as d,goal_contract068 as c
from fixtures070 import state,files,READ,CRIT
from test_bank070 import other_files
from read_pilot070 import ReadPilot,sha
from readpilot_experience070 import ReadExperience
from bank070 import BANK_KEY
read1=READ.replace('Mono.wav','Narracja.wav').replace('Logo.png','Ikona.png').replace('Tabela.csv','Spis.csv')
crit1=CRIT.replace('Mono.wav','Narracja.wav').replace('Logo.png','Ikona.png').replace('Tabela.csv','Spis.csv')
read2=READ.replace('Mono.wav','Szum.wav').replace('Logo.png','Plansza.png').replace('Tabela.csv','Koszyk.csv')
crit2=CRIT.replace('Mono.wav','Szum.wav').replace('Logo.png','Plansza.png').replace('Tabela.csv','Koszyk.csv')
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)/'synthetic';self.root.mkdir()
  old=files();new=other_files(self.root)
  for n in new:(self.root/n).unlink()
  self.original={'Narracja.wav':old['Mono.wav'],'Ikona.png':old['Logo.png'],'Spis.csv':old['Tabela.csv'],'Szum.wav':new['Stereo.wav'],'Plansza.png':new['Banner.png'],'Koszyk.csv':new['Lista.csv']}
  for n,b in self.original.items():(self.root/n).write_bytes(b)
  self.key=os.urandom(32);self.bk=os.urandom(32);self.clock=1000000;self.mono=100;self.generation=1;self.events={}
  self.db=str(Path(self.tmp.name)/'chat.sqlite');self.open()
  self.mem.add('legacy synthetic task','legacy synthetic lesson')
  self.old_lessons=self.mem.db.execute('SELECT * FROM lessons').fetchall()
  self.st.chat.db.execute('INSERT INTO chat_options(name,value) VALUES(?,?)',('legacy-test','preserved'));self.st.chat.db.commit()
 def open(self,key=None,bk=None,enabled=True):
  self.st,self.mem=state(self.root,self.db)
  self.p=ReadPilot(self.st,self.key if key is None else key,enabled=enabled,now=lambda:self.clock)
  self.e=ReadExperience(self.p,self.bk if bk is None else bk,host_generation=lambda:self.generation,host_accept=self.accept,enabled=True,now=lambda:self.mono,wall=lambda:self.clock)
  self.u=self.e.state
 def accept(self,event,kind,token):
  if kind=='manage':
   event,id,action=event;wanted=(kind,token,id,action)
  else:wanted=(kind,token)
  return self.events.pop(event,None)==wanted if isinstance(event,str) else False
 def click(self,kind,token,*args):
  key=os.urandom(16).hex();self.events[key]=(kind,token,*args);return key
 def tearDown(self):
  self.assertEqual(self.mem.db.execute('SELECT * FROM lessons').fetchall(),self.old_lessons)
  self.assertEqual(self.st.chat.db.execute('SELECT value FROM chat_options WHERE name=?',('legacy-test',)).fetchone()[0],'preserved')
  self.mem.db.close();self.assertEqual({x.name:x.read_bytes() for x in self.root.iterdir()},self.original);self.tmp.cleanup()
 def spec(self,which):
  names=('Narracja.wav','Ikona.png','Spis.csv') if which==1 else ('Szum.wav','Plansza.png','Koszyk.csv')
  read,crit=(read1,crit1) if which==1 else (read2,crit2)
  # Independent expected literal task, not generated from parser output.
  obs=[{'id':'audio','path':names[0],'tool':'wav','metric':'Hz'},{'id':'picture','path':names[1],'tool':'png','metric':'wymiary'},{'id':'table','path':names[2],'tool':'csvstructure','metric':'rekordy'}]
  rules=[{'lhs':'audio','relation':'=','rhs':{'literal':[8000]}},{'lhs':'picture','relation':'>=','rhs':{'literal':[500,400]}},{'lhs':'table','relation':'=','rhs':{'literal':[2]}}]
  return read,crit,{'goal_sha':sha(read+'\n'+crit),'project':self.st.chat.project_key(),'outcome':'compare','observations':obs,'criteria':rules},list(names)
 def prepare(self,i):
  read,crit,s,paths=self.spec(i);return self.p.prepare(read,crit,s,paths,s,explicit_event=True)
 def run_one(self,i):
  candidate=self.prepare(i);result=self.p.select(candidate['token'],explicit_selection=True);self.assertEqual(result['status'],'verified');return result
 def teach(self):
  self.run_one(1);m=self.u.offer();self.assertIsNotNone(m);self.assertEqual(m['checks'],3)
  rid=self.u.learn(m['challenge'],self.click('learn',m['challenge']));self.assertIsNotNone(rid);return rid
 def test_01_teach_review_then_fresh_and_restart(self):
  prep=self.prepare(1);self.assertIsNone(self.u.offer());first=self.p.select(prep['token'],explicit_selection=True)
  m=self.u.offer();self.assertIsNotNone(m);self.assertIsNone(self.u.learn(m['challenge'],'untrusted'))
  self.assertIsNone(self.u.learn(m['challenge'],self.click('learn',m['challenge'])))
  m=self.u.offer();rid=self.u.learn(m['challenge'],self.click('learn',m['challenge']));self.assertIsNotNone(rid)
  raw=self.u.bank._raw();self.assertNotIn('Narracja.wav',raw);self.assertNotIn('8000 Hz',raw)
  self.mem.db.close();self.open();self.assertEqual(self.u.list()['rows'][0]['id'],rid)
  second=self.prepare(2);before=self.st.chat.history();summary=self.u.suggest();self.assertEqual(summary['receipt_id'],rid)
  self.assertIsNone(self.p.runstore(self.p.pending[1]).load())
  self.assertEqual(self.st.chat.history(),before);self.assertNotIn('Szum.wav',c.canonical(summary));self.assertNotIn('8000',c.canonical(summary))
  self.assertTrue(self.u.select(summary['challenge'],self.click('select',summary['challenge'])))
  self.assertIsNone(self.p.runstore(self.p.pending[1]).load()) # selection grants no dispatch
  b=io.BytesIO()
  with wave.open(b,'wb') as w:w.setparams((2,2,22050,4,'NONE','not compressed'));w.writeframes(struct.pack('<hhhhhhhh',0,1,-1,0,1,-1,0,1))
  self.original['Szum.wav']=b.getvalue();(self.root/'Szum.wav').write_bytes(b.getvalue())
  second_result=self.p.select(second['token'],explicit_selection=True)
  self.assertIn('22050 Hz',second_result['answer']);self.assertIn('600 × 450',second_result['answer']);self.assertIn('rekordy danych 3',second_result['answer'])
  self.assertNotEqual(first['receipt_sha'],second_result['receipt_sha'])
 def test_02_stale_goal_view_and_input_authority(self):
  self.run_one(1);m=self.u.offer();self.assertIsNotNone(m)
  self.prepare(2);self.assertIsNone(self.u.learn(m['challenge'],self.click('learn',m['challenge'])))
  self.assertIsNone(self.u.bank._raw());self.assertIsNone(self.u.suggest())
  self.p.before_legacy_turn();self.run_one(1);m=self.u.offer();self.generation+=2
  self.assertIsNone(self.u.learn(m['challenge'],self.click('learn',m['challenge'])))
  self.assertIsNone(self.u.bank._raw())
  m=self.u.offer();(self.root/'Narracja.wav').write_bytes(b'changed')
  self.assertIsNone(self.u.learn(m['challenge'],self.click('learn',m['challenge'])));self.assertIsNone(self.u.bank._raw())
  (self.root/'Narracja.wav').write_bytes(self.original['Narracja.wav'])
  m=self.u.offer();self.mono+=31;self.assertIsNone(self.u.learn(m['challenge'],self.click('learn',m['challenge'])))
  m=self.u.offer();check=self.u.bank.fresh
  def scope_changes(b,row):
   result=check(b,row);self.generation+=2;return result
  self.u.bank.fresh=scope_changes
  self.assertIsNone(self.u.learn(m['challenge'],self.click('learn',m['challenge'])))
  self.assertIsNone(self.u.bank._raw())
 def test_03_manage_lost_key_and_legacy(self):
  rid=self.teach();m=self.u.list();token=m['challenge']
  self.assertFalse(self.u.manage(token,rid,'delete',self.click('manage',token,rid,'revoke')))
  m=self.u.list();token=m['challenge'];self.assertTrue(self.u.manage(token,rid,'revoke',self.click('manage',token,rid,'revoke')))
  self.assertEqual(self.u.list()['rows'][0]['status'],'revoked')
  self.mem.db.close();self.open(os.urandom(32));self.assertEqual(self.u.list()['state'],'unavailable')
  self.mem.db.close();self.open();m=self.u.list();self.assertEqual(m['rows'][0]['status'],'revoked')
  token=m['challenge'];self.assertTrue(self.u.manage(token,rid,'delete',self.click('manage',token,rid,'delete')))
  self.assertEqual(self.u.list(),{'state':'ready','rows':[]})
  ordinary=self.e.legacy('chat_send',{'text':'co potrafisz?'});self.assertIn('answer',ordinary);self.assertIsNone(self.u.offer())
 def test_04_forged_presentation_and_wrong_method(self):
  self.run_one(1);latest=self.p.latest()
  self.st.chat.db.execute('UPDATE chat_messages SET content=? WHERE id=?',('forged',latest[0]));self.st.chat.db.commit();self.assertIsNone(self.u.offer())
  self.st.chat.db.execute('UPDATE chat_messages SET content=? WHERE id=?',(latest[2],latest[0]));self.st.chat.db.commit()
  m=self.u.offer();rid=self.u.learn(m['challenge'],self.click('learn',m['challenge']));self.assertIsNotNone(rid)
  read,crit,s,paths=self.spec(2);newcrit=crit.replace('8000 Hz','16000 Hz');s['goal_sha']=sha(read+'\n'+newcrit);s['criteria'][0]['rhs']['literal']=[16000]
  self.p.prepare(read,newcrit,s,paths,s,explicit_event=True);self.assertIsNone(self.u.suggest())
if __name__=='__main__':unittest.main(verbosity=2)
