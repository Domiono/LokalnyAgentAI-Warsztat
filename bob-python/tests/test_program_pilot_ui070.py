from pathlib import Path
import tempfile,unittest,os,json,copy
from agent import Workspace,Memory
from gui import State
import program_advice070 as a,program_pilot_gui070 as p,flow_program070 as f
from test_flow_program070 import node_values
FORM={"title":"Dystans miesięczny","inputs":[{"label":"Liczba dni","min":"1","max":"30","integer":True},{"label":"Kilometry dziennie","min":"0","max":"1000","integer":False}],"operations":[{"label":"Kilometry razem","left":"p1","operator":"*","right":"p2","yes":"","no":""}],"outputs":["r1"]}
GOAL="Policz przejechane kilometry w miesiącu."
class NoModel:
 def is_ready(self):return False
 def complete(self,*x):raise AssertionError()
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.project=self.root/'project';self.project.mkdir();(self.project/'keep.txt').write_bytes(b"untouched");self.key=os.urandom(32);self.open()
 def open(self):
  self.mem=Memory(str(self.root/'chat.db'));self.s=State(Workspace(self.project),self.mem,NoModel());self.s._program070_host_key_provider=lambda *x:self.key
 def tearDown(self):
  self.assertEqual(list(self.project.iterdir()),[self.project/'keep.txt']);self.assertEqual((self.project/'keep.txt').read_bytes(),b"untouched");self.mem.db.close();self.tmp.cleanup()
 def act(self,name,d={}):return self.s.action('pilot070_program_'+name,d)
 def enable(self):self.act('enable',{'confirmation':True})
 def manual(self,form=FORM):return self.act('manual',{'objective':GOAL,'form':form})
 def select(self,r):return self.act('select',{'token':r['token'],'graph_sha':r['graph_sha'],'confirmation':True})
 def keep(self,r):return self.act('keep',{'token':r['token'],'source_sha':r['source_sha'],'confirmation':True})
 def test_actual_lifecycle(self):
  self.assertFalse(self.act('status')['enabled'])
  with self.assertRaises(ValueError):self.manual()
  self.enable();self.assertEqual(self.act('prepare',{'objective':GOAL})['status'],'clarify')
  r=self.manual();self.assertIn("Kilometry razem = Liczba dni*Kilometry dziennie",r['preview'])
  self.assertEqual(self.act('status')['saved'],[])
  q=self.select(r);self.assertEqual(q['status'],'awaiting_approval');self.assertEqual(self.act('status')['saved'],[])
  k=self.keep(q);raw=p.download(self.s,{'id':k['id']})
  self.assertEqual(raw,f.source_archive(a.manual(FORM)))
  self.assertEqual(node_values(raw,{'p1':'9','p2':'15'})['rows'][0]['value'],'135')
  history=self.s.chat.history();self.mem.db.close();self.open();self.assertEqual(history,self.s.chat.history());self.assertEqual(raw,p.download(self.s,{'id':k['id']}))
  with self.assertRaises(ValueError):self.keep(q)
 def test_cancel_stale_and_retained_scope(self):
  self.enable();r=self.manual();q=self.select(r);self.act('discard',{'confirmation':True,'token':q['token']})
  with self.assertRaises(ValueError):self.keep(q)
  q=self.select(self.manual());self.s.chat.send('Oblicz 2+3')
  with self.assertRaises(ValueError):self.keep(q)
  k=self.keep(self.select(self.manual()));old=self.s.w.root;self.s.w.root=self.root
  with self.assertRaises(ValueError):p.download(self.s,{'id':k['id']})
  self.s.w.root=old;self.act('disable',{'confirmation':True})
  with self.assertRaises(ValueError):p.download(self.s,{'id':k['id']})
 def test_missing_and_invalid_hold(self):
  self.enable()
  for mut in [lambda x:x['inputs'][1].update(label=x['inputs'][0]['label']),lambda x:x['operations'][0].update(left='x'),lambda x:x['inputs'][0].update(min='99',max='2')]:
   form=copy.deepcopy(FORM);mut(form)
   with self.assertRaises(ValueError):self.manual(form)
  self.assertEqual(self.s.chat.history(),[]);self.assertIsNone(p.pilot(self.s).pending)
 def test_advisory_no_effect_and_unseen_condition(self):
  self.enable();g=a.manual(FORM);g['title']='Wynik zmiany'
  class Model:
   def is_ready(self):return True
   def complete(self,msg,tools):
    assert not tools and len(msg)==2
    return {'content':json.dumps({'name':'final','arguments':{'text':json.dumps(g)}})}
  self.s.agent.model=Model()
  r=self.act('prepare',{'objective':'Pokaż wynik zmiany.'});self.assertEqual(r['status'],'advisory_only');self.assertFalse(self.act('status')['saved'])
  self.act('discard',{'confirmation':True,'token':r['token']})
  form=copy.deepcopy(FORM);form['operations'][0].update(label='Ocena',operator='gte',yes='Gotowe',no='Brakuje')
  k=self.keep(self.select(self.manual(form)));raw=p.download(self.s,{'id':k['id']})
  self.assertEqual(node_values(raw,{'p1':'9','p2':'15'})['rows'][0]['value'],'Brakuje')
  self.assertEqual(node_values(raw,{'p1':'9','p2':'8'})['rows'][0]['value'],'Gotowe')
 def test_exact_cross_pilot_authority(self):
  import public_pilot_gui070 as public,read_pilot_gui070 as read
  self.s._public070_host_key_provider=lambda *x:os.urandom(32)
  self.s._pilot070_host_key_provider=lambda *x:os.urandom(32)
  self.enable();self.s.action('pilot070_public_enable',{'confirmation':True})
  data={'url_a':'https://a.example.org/doc','url_b':'https://b.example.org/doc','topic':'masy Lira bez akumulatora','phrase':'Obudowa Lira jest aluminiowa.','measure_before':'Masa Lira bez akumulatora wynosi','measure_unit':'kg','measure_after':'w obudowie.'}
  review=self.s.action('pilot070_public_prepare',data);host=public.get(self.s)
  bad=copy.deepcopy(FORM);bad['inputs'][0]['max']='-1'
  with self.assertRaises(ValueError):self.manual(bad)
  self.assertEqual(host.review.token,review['token'])
  new=self.manual();self.assertIsNone(host.review)
  newer=self.manual()
  with self.assertRaises(ValueError):self.act('discard',{'confirmation':True,'token':new['token']})
  self.assertEqual(p.pilot(self.s).pending[2],newer['token'])
  self.s.action('pilot070_read_enable',{'confirmation':True})
  with self.assertRaises(ValueError):self.s.action('pilot070_read_prepare',{'read_goal':'sprawdź','criteria_goal':'brak'})
  self.assertEqual(p.pilot(self.s).pending[2],newer['token'])
  # Actual safe local read of existing file; malformed criteria held above.
  (self.project/'keep.txt').write_bytes(b'untouched')
  from unittest.mock import patch
  # Use actual CSV/PNG/WAV fixture in a different temp project, preserving originals.
  with tempfile.TemporaryDirectory() as td:
   import io,struct,zlib,wave
   root=Workspace(td).root;w,h=400,220
   def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
   png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\0'*(w*3))*h))+chunk(b'IEND',b'')
   stream=io.BytesIO()
   with wave.open(stream,'wb') as wav:wav.setparams((1,2,8000,4,'NONE','not compressed'));wav.writeframes(struct.pack('<hhhh',0,32767,-32768,0))
   orig={'Tabela.csv':b'Nazwa,Cena\nA,1\nB,2\n','Mono.wav':stream.getvalue(),'Logo.png':png}
   for path,raw in orig.items():(root/path).write_bytes(raw)
   READ='Podaj częstotliwość próbkowania Mono.wav, a w Logo.png rozdzielczość i liczbę rekordów Tabela.csv.'
   CRIT='Czy te wyniki spełniają warunki: Mono.wav ma dokładnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokładnie 2 rekordy?'
   old=self.s.w.root;self.s.w.root=root
   # New program in current scoped project.
   current=self.manual()
   rr=self.s.action('pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT})
   self.assertIsNone(p.pilot(self.s).pending)
   with self.assertRaises(ValueError):self.select(current)
   self.assertEqual(read.pilot(self.s).pending[0],rr['token'])
   # Valid public review is still advisory: no revoke of local plan until start.
   pr=self.s.action('pilot070_public_prepare',data)
   self.assertEqual(read.pilot(self.s).pending[0],rr['token'])
   # Actual program accepts a new typed local intent, clears both live prior reviews.
   current=self.manual();self.assertIsNone(read.pilot(self.s).pending);self.assertIsNone(host.review)
   pr=self.s.action('pilot070_public_prepare',data)
   with self.assertRaises(ValueError):public.execute(self.s,{'op':'start','token':'stale','confirmation':True},lambda e:None,lambda:True)
   self.assertEqual(p.pilot(self.s).pending[2],current['token'])
   # Start an exact public goal but cancel before any network transport. Actual
   # host state transition occurs and supersedes old program, no external traffic.
   with patch('public_web.pinned_ip',side_effect=AssertionError('no public GET')):
    public.execute(self.s,{'op':'start','token':pr['token'],'confirmation':True},lambda e:None,lambda:True)
   self.assertIsNone(p.pilot(self.s).pending)
   self.assertEqual({q.name:q.read_bytes() for q in root.iterdir()},orig)
   self.s.w.root=old
 def _public_review(self):
  import public_pilot_gui070 as public
  self.s._public070_host_key_provider=lambda *x:self.key
  self.s.action('pilot070_public_enable',{'confirmation':True})
  args={'url_a':'https://a.example.org/doc','url_b':'https://b.example.org/doc','topic':'masy Lira bez akumulatora','phrase':'Obudowa Lira jest aluminiowa.','measure_before':'Masa Lira bez akumulatora wynosi','measure_unit':'kg','measure_after':'w obudowie.'}
  review=self.s.action('pilot070_public_prepare',args)
  return public.get(self.s),review,args
 def _advisory(self,callback,valid=True):
  goal=a.manual(FORM)
  class Model:
   def is_ready(self):return True
   def complete(self,msg,tools):
    assert not tools and len(msg)==2
    callback()
    return {'content':json.dumps({'name':'final','arguments':{'text':json.dumps(goal if valid else {})}})}
  self.s.agent.model=Model()
  return self.act('prepare',{'objective':'Nowe obliczenie miesięczne.'})
 def test_reentrant_valid_advisory_holds_latest_exact_owner(self):
  self.enable();original=self.manual();pilot=p.pilot(self.s);host,review,args=self._public_review()
  old_history=self.s.chat.history();old_slot=pilot.pending;original_epoch=self.s.chat.browser_epoch068
  self.s.agent.model=NoModel()
  self.assertEqual(self.act('prepare',{'objective':'Nowe obliczenie miesięczne.'})['status'],'clarify')
  self.assertIs(pilot.pending,old_slot);self.assertEqual(host.review.token,review['token']);self.assertEqual(self.s.chat.history(),old_history)
  # The actual local model adapter consumes a synthetic bounded response. Any
  # reentrant state change during that response must prevent old acceptance.
  def epoch_change():self.s.chat.browser_epoch068+=1
  with self.assertRaises(ValueError):self._advisory(epoch_change)
  self.assertIs(pilot.pending,old_slot);self.assertEqual(host.review.token,review['token']);self.assertEqual(self.s.chat.history(),old_history)
  self.s.chat.browser_epoch068=original_epoch
  old=self.s.w.root
  def project_change():self.s.w.root=self.root
  with self.assertRaises(ValueError):self._advisory(project_change)
  self.assertIs(pilot.pending,old_slot);self.assertEqual(host.review.token,review['token']);self.s.w.root=old
  # Peer advisory replacement has no user row or epoch change; exact peer
  # review identity still protects the newer public review.
  newer_public=[]
  def public_changed():newer_public.append(self.s.action('pilot070_public_prepare',dict(args,topic='inna masa Lira')))
  with self.assertRaises(ValueError):self._advisory(public_changed)
  self.assertIs(pilot.pending,old_slot);self.assertEqual(host.review.token,newer_public[0]['token']);self.assertEqual(old_history,self.s.chat.history())
  # A genuinely accepted newer program may replace peers, but the delayed
  # outer response cannot revoke that new slot or append an extra user row.
  newer=[]
  def accepted():newer.append(self.manual())
  with self.assertRaises(ValueError):self._advisory(accepted)
  self.assertEqual(pilot.pending[2],newer[0]['token']);self.assertIsNone(host.review)
  self.assertEqual(self.s.chat.history()[-1]['content'],GOAL)
  self.assertEqual(len(self.s.chat.history()),len(old_history)+2)
  self.assertEqual(self.select(newer[0])['status'],'awaiting_approval')
 def test_exact_latest_content_and_invalid_model_hold(self):
  self.enable();self.manual();pilot=p.pilot(self.s);host,review,args=self._public_review();slot=pilot.pending
  def mutate_latest():
   with self.s.chat.db:self.s.chat.db.execute("UPDATE chat_messages SET content='Zmiana w tej samej wiadomości' WHERE id=?",(slot[0]['turn'],))
  epoch=self.s.chat.browser_epoch068
  with self.assertRaises(ValueError):self._advisory(mutate_latest)
  self.assertEqual(self.s.chat.browser_epoch068,epoch);self.assertIs(pilot.pending,slot);self.assertEqual(host.review.token,review['token'])
  history=self.s.chat.history()
  self.assertEqual(self._advisory(lambda:None,False)['status'],'clarify')
  self.assertEqual(self.s.chat.history(),history);self.assertIs(pilot.pending,slot);self.assertEqual(host.review.token,review['token'])
 def test_failed_accepted_row_transaction_preserves_all_prior_state(self):
  import sqlite3
  from unittest.mock import patch
  self.enable();self.manual();pilot=p.pilot(self.s);host,review,args=self._public_review()
  history=self.s.chat.history();slot=pilot.pending;epoch=self.s.chat.browser_epoch068;inc=pilot.incarnation
  # Real SQL failure after the prior assistant closure INSERT. The entire
  # closure + new user transaction must roll back, not mutate prior owners.
  with self.s.chat.db:self.s.chat.db.execute("CREATE TEMP TRIGGER refuse_new_user BEFORE INSERT ON chat_messages WHEN NEW.role='user' BEGIN SELECT RAISE(ABORT,'fixture refusal'); END")
  with self.assertRaises(sqlite3.IntegrityError):self.manual()
  self.assertEqual(self.s.chat.history(),history);self.assertEqual(self.s.chat.browser_epoch068,epoch);self.assertEqual(pilot.incarnation,inc);self.assertIs(pilot.pending,slot);self.assertEqual(host.review.token,review['token'])
  with self.s.chat.db:self.s.chat.db.execute("DROP TRIGGER refuse_new_user")
  # Actual sealing failure after new user INSERT also rolls back complete rows.
  with patch.object(pilot,'seal',side_effect=ValueError('fixture seal failure')):
   with self.assertRaises(ValueError):self.manual()
  self.assertEqual(self.s.chat.history(),history);self.assertEqual(self.s.chat.browser_epoch068,epoch);self.assertEqual(pilot.incarnation,inc);self.assertIs(pilot.pending,slot);self.assertEqual(host.review.token,review['token'])
  # Valid accepted replacement retains one explicit prior closure and a new
  # user, then closes other pilot. Stale earlier callbacks are still inert.
  accepted=self.manual();self.assertIsNone(host.review);self.assertEqual(len(self.s.chat.history()),len(history)+2)
  self.assertEqual(self.s.chat.history()[-2]['content'],'Plan programu został odrzucony. Nie zapisano źródeł i niczego nie uruchomiono.')
  self.assertEqual(pilot.pending[2],accepted['token'])
