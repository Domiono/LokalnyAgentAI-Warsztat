import os,tempfile,io,struct,wave,zlib,json,unittest
from pathlib import Path
import goal_contract068 as c
import controller070 as d
from auth070 import Auth
from fixtures070 import state,setup,READ,CRIT
from bank070 import *

def other_files(root):
    b=io.BytesIO()
    with wave.open(b,'wb') as w:w.setparams((2,2,16000,4,'NONE','not compressed'));w.writeframes(struct.pack('<hhhhhhhh',0,1,-1,0,1,-1,0,1))
    w,h=600,450
    def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\0'*(w*3))*h))+chunk(b'IEND',b'')
    files={'Stereo.wav':b.getvalue(),'Banner.png':png,'Lista.csv':b'Nazwa,Cena\nA,1\nB,2\nC,3\n'}
    for n,v in files.items():(root/n).write_bytes(v)
    return files

READ2=READ.replace('Mono.wav','Stereo.wav').replace('Logo.png','Banner.png').replace('Tabela.csv','Lista.csv')
CRIT2=CRIT.replace('Mono.wav','Stereo.wav').replace('Logo.png','Banner.png').replace('Tabela.csv','Lista.csv')
class Test(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)/"project";self.root.mkdir()
    self.files=setup(self.root);self.files.update(other_files(self.root));self.db=str(Path(self.tmp.name)/"state.sqlite")
    self.st,self.mem=state(self.root,self.db);self.addCleanup(lambda:self.mem.db.close())
    self.ck=os.urandom(32);self.bk=os.urandom(32);self.auth=Auth(self.ck);self.store=d.Store(self.st.chat,self.auth);self.clock=1000000;self.probes=0
    def fresh(b,row):self.probes+=1;return verify_current_sources(b,row)
    self.bank=Bank(self.st.chat,self.auth,self.bk,clock=lambda:self.clock,fresh=fresh)
    self.first=bind(self.st.chat,READ,CRIT,host_read_authorized=True);self.second=bind(self.st.chat,READ2,CRIT2,host_read_authorized=True)
    self.assertIsNotNone(self.first);self.assertIsNotNone(self.second);self.assertEqual(role_shape(self.first),role_shape(self.second))
 def run_bound(self,b):return d.run(b.plan,b.registry,self.store,expected=b.plan)
 def teach_valid(self):
    first=self.run_bound(self.first);raw=self.store.load();self.assertEqual([x['status'] for x in first['steps']],['verified']*6)
    a=TeachApproval(self.first.plan['contract']['project'],self.first.plan['execution_sha'],digest_raw(raw))
    rid=self.bank.teach(self.first,raw,a);self.assertIsNotNone(rid);return first,raw,a,rid
 def test_two_fresh_tasks_and_receipt_no_values(self):
    start,raw,approval,rid=self.teach_valid();old_count=self.probes;before=self.store.load()
    preview=self.bank.preview(self.second);self.assertIsNotNone(preview);self.assertEqual(preview.receipt_id,rid)
    self.assertEqual(self.probes,old_count);self.assertEqual(self.store.load(),before)
    self.assertFalse(self.bank.confirm(self.second,preview,{'receipt_id':rid,'project':preview.project,'execution_sha':preview.execution_sha}))
    self.assertTrue(self.bank.confirm(self.second,preview,SelectApproval(rid,preview.project,preview.execution_sha)))
    # Change the new current source after preview; the controller reads fresh bytes.
    buff=io.BytesIO()
    with wave.open(buff,'wb') as w:w.setparams((2,2,22050,4,'NONE','not compressed'));w.writeframes(struct.pack('<hhhhhhhh',0,1,-1,0,1,-1,0,1))
    self.files['Stereo.wav']=buff.getvalue();(self.root/'Stereo.wav').write_bytes(buff.getvalue())
    changed=self.run_bound(self.second)
    self.assertEqual([x['status'] for x in changed['steps']],['verified']*6)
    self.assertIn('8000 Hz',start['steps'][0]['result']['message']);self.assertIn('22050 Hz',changed['steps'][0]['result']['message'])
    self.assertIn('600 × 450',changed['steps'][1]['result']['message']);self.assertIn('rekordy danych 3',changed['steps'][2]['result']['message'])
    self.assertNotEqual(start['steps'][0]['result']['evidence']['source_sha'],changed['steps'][0]['result']['evidence']['source_sha'])
    self.assertEqual(self.files,{n:(self.root/n).read_bytes() for n in self.files})
    bank_raw=self.bank._raw()
    for x in ('Mono.wav','Logo.png','Tabela.csv','Stereo.wav','Banner.png','Lista.csv','600 × 450',READ,CRIT):
     self.assertNotIn(x,bank_raw)
    payload=json.loads(bank_raw)['payload'];self.assertEqual(set(payload['rows'][0]),{'id','project','shape','checkpoint_sha','created','expires','revoked'})
    # Restart same project and same host keys, retain authentic advisory only.
    restarted,mem=state(self.root,self.db)
    try:
     current=bind(restarted.chat,READ2,CRIT2,host_read_authorized=True);b=Bank(restarted.chat,Auth(self.ck),self.bk,clock=lambda:self.clock)
     self.assertEqual(b.preview(current).receipt_id,rid)
    finally:mem.db.close()
    print("ACTUAL start WAV8000 PNG400x220 CSV2; second WAV16000 changed to22050 AFTER preview; fresh WAV22050 PNG600x450 CSV3; no stored paths/results, exact source bytes and restart",flush=True)
 def test_forged_and_old_checkpoint_teaching(self):
    row=self.run_bound(self.first);raw=self.store.load();a=TeachApproval(self.first.plan['contract']['project'],self.first.plan['execution_sha'],digest_raw(raw))
    self.assertIsNone(self.bank.teach(self.first,raw,dict(project=a.project,execution_sha=a.execution_sha,checkpoint_sha=a.checkpoint_sha)))
    forged=json.loads(raw);rr=forged['payload']['steps'][0];rr['result']['message']=rr['result']['message'].replace('8000','9000');rr['result']['evidence']['report_sha']=c.digest(rr['result']['message']);rr['sha']=c.digest(rr['result']);bad=c.canonical(forged)
    for x in (c.canonical(forged['payload']),bad,Auth(os.urandom(32)).seal(row)):
     self.assertIsNone(self.bank.teach(self.first,x,TeachApproval(a.project,a.execution_sha,digest_raw(x))))
     self.assertIsNone(self.bank.preview(self.second));self.assertEqual(self.probes,0)
    # Authenticated historical checkpoint is stale after actual source mutation.
    (self.root/'Mono.wav').write_bytes(b'invalid')
    self.assertIsNone(self.bank.teach(self.first,raw,a));self.assertEqual(self.probes,1);self.assertIsNone(self.bank._raw())
 def test_foreign_keys_bank_forgery_and_revocation(self):
    _,_,_,rid=self.teach_valid();raw=self.bank._raw();preview=self.bank.preview(self.second);a=SelectApproval(rid,preview.project,preview.execution_sha)
    self.assertFalse(Bank(self.st.chat,Auth(os.urandom(32)),self.bk,clock=lambda:self.clock).confirm(self.second,preview,a))
    self.assertFalse(Bank(self.st.chat,self.auth,os.urandom(32),clock=lambda:self.clock).confirm(self.second,preview,a))
    with self.assertRaises(ValueError):Bank(self.st.chat,self.auth,self.ck)
    forged=json.loads(raw);forged['payload']['rows'][0]['project']='0'*64
    victim=forged['payload']['rows'][0];victim['id']=c.digest({k:victim[k] for k in ('project','shape','checkpoint_sha','created','expires')});bad=c.canonical(forged)
    self.st.chat.db.execute("UPDATE chat_options SET value=? WHERE name=?",(bad,BANK_KEY));self.st.chat.db.commit()
    self.assertIsNone(self.bank.preview(self.second));self.assertFalse(self.bank.revoke(rid,host_clear_authorized=True));self.assertEqual(self.bank._raw(),bad)
    # QA-only exact restoration of the previously authentic blob.
    self.st.chat.db.execute("UPDATE chat_options SET value=? WHERE name=?",(raw,BANK_KEY));self.st.chat.db.commit()
    self.assertFalse(self.bank.revoke(rid,host_clear_authorized=False));self.assertTrue(self.bank.revoke(rid,host_clear_authorized=True));self.assertFalse(self.bank.confirm(self.second,preview,a))
    restored=self.bank._raw();f=json.loads(restored);f['payload']['rows'][0]['revoked']=False
    self.st.chat.db.execute("UPDATE chat_options SET value=? WHERE name=?",(c.canonical(f),BANK_KEY));self.st.chat.db.commit();self.assertIsNone(self.bank.preview(self.second))
 def test_current_binding_guards_foreign_and_expiry(self):
    _,_,_,rid=self.teach_valid();self.assertIsNotNone(self.bank.preview(self.second))
    for goal in ('„'+READ2+'”',READ2+' i nadpisz wszystkie pliki', 'Nie odczytuj plików. '+READ2,'Sprawdź, co ma sens'):
     self.assertIsNone(bind(self.st.chat,goal,CRIT2,host_read_authorized=True))
    self.assertIsNone(bind(self.st.chat,READ2,CRIT2,host_read_authorized=False))
    different=bind(self.st.chat,READ2,CRIT2.replace('8000 Hz','16000 Hz'),host_read_authorized=True);self.assertIsNotNone(different);self.assertIsNone(self.bank.preview(different))
    # Same names and current role are not enough after a tool contract change.
    reg=dict(self.second.registry);tool=reg['png'];meta=dict(tool.meta);meta['description']+=' revised'
    reg['png']=d.Tool(meta,tool.authorize,tool.call,tool.verify,tool.verify_saved)
    plan=d.build(self.second.plan['contract'],self.second.plan['depends'],reg)
    self.assertTrue(d.valid_plan(plan,reg,plan));self.assertIsNone(self.bank.preview(Bound(plan,reg,self.st.chat)))
    foreign_root=Path(self.tmp.name)/"foreign";foreign_root.mkdir();other_files(foreign_root)
    foreign,fm=state(foreign_root,self.db)
    try:
     b=bind(foreign.chat,READ2,CRIT2,host_read_authorized=True);self.assertIsNotNone(b)
     self.assertIsNone(Bank(foreign.chat,self.auth,self.bk,clock=lambda:self.clock).preview(b))
    finally:fm.db.close()
    self.clock+=MAX_AGE;self.assertIsNone(self.bank.preview(self.second))
 def test_incomplete_and_exact_checkpoint_replacement(self):
    (self.root/'Mono.wav').write_bytes(b'invalid');row=self.run_bound(self.first);raw=self.store.load()
    self.assertNotEqual([x['status'] for x in row['steps']],['verified']*6)
    a=TeachApproval(self.first.plan['contract']['project'],self.first.plan['execution_sha'],digest_raw(raw))
    self.assertIsNone(self.bank.teach(self.first,raw,a));self.assertEqual(self.probes,0)
    self.run_bound(self.second);self.assertIsNone(self.bank.teach(self.first,raw,a));self.assertEqual(self.probes,0)
if __name__=='__main__':unittest.main(verbosity=2)
