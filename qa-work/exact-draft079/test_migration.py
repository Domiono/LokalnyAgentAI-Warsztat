import os,sys,pathlib,json,hashlib,sqlite3
D=pathlib.Path(__file__).parent.resolve();arm,phase,rootarg=sys.argv[1:];R=pathlib.Path(rootarg).resolve();assert R.parent==pathlib.Path(os.environ["BOB_DRAFT_SCRATCH"]).resolve() and R.name=="migration";B=pathlib.Path(os.environ["BOB_DRAFT_NEW" if arm=="new" else "BOB_DRAFT_OLD"]).resolve()/"bob-python";sys.path.insert(0,str(B)); OUT=pathlib.Path(os.environ["BOB_DRAFT_PROOF"]).resolve()/"native-runtime"
from gui import State,PhotoOnlyModel
from agent import Workspace,Memory
calls=[]
def audit(e,a):
 if e in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.sendto','subprocess.Popen'):calls.append(e);raise AssertionError('external attempt')
sys.addaudithook(audit)
class NoModel(PhotoOnlyModel):
 def complete(self,*a,**k):calls.append('model');raise AssertionError('model attempt')
def send(s,txt):return s.action('chat_send',{'text':txt,'network_ceiling071':'local_only'})['answer']
def held(s,key):
 try:s.action('apply',{'id':key})
 except (ValueError,KeyError):return True
 raise AssertionError('stale button accepted')
def stored(m):return m.db.execute('SELECT anchor,content FROM chat_patch_draft').fetchone()
def lastwire(m):return json.loads(m.db.execute('SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1').fetchone()[0])
def sha(b):return hashlib.sha256(b).hexdigest()
rows=[]
def diagnostic(cls,exc,tb):
 print("HOLD exact-draft migration phase="+phase+" exception="+(cls.__name__ if cls.__name__ in ("AssertionError","ValueError","KeyError","OSError","PermissionError","OperationalError","RuntimeError") else "UNKNOWN"),file=sys.stderr)
sys.excepthook=diagnostic
for c in json.loads((D/'locked.json').read_text()):
 x=R/c['id'];project=x/'project';f=project/c['path'];other=project/'Legacy.py';source=c['source'].encode();expected=c['expected'].encode();oldb=b'def add(a,b):\n    return a-b\n';newb=oldb.replace(b'a-b',b'a+b');db=x/'memory.sqlite'
 if phase=='old1':project.mkdir(parents=True);f.write_bytes(source);other.write_bytes(oldb)
 m=Memory(db);s=State(Workspace(project),m,NoModel(),False)
 try:
  if phase=='old1':
   m.add('Syntetyczna metoda','Zachowaj wpis przy migracji.');s.chat.add('user','Syntetyczna stara propozycja');p=s.w.propose('Legacy.py',newb.decode());a=s.chat.diagnosis_anchor(p);s.chat.result('Syntetyczna stara poprawka.',anchor=a);assert s.chat.drafts.load()[0]==a and json.loads(stored(m)[0])['kind']=='patch';assert other.read_bytes()==oldb;res={'legacy_created':True}
  elif phase=='new1':
   a=s.chat.drafts.load()[0];assert a['kind']=='patch' and 'exact_old079' not in a;assert a['proposal'] in s.w.pending;assert other.read_bytes()==oldb;assert 'Poprawka czeka' in send(s,'Wznów poprawkę');assert json.loads(stored(m)[0])['kind']=='patch';res={'legacy_upgraded':True}
  elif phase=='old2':
   a=s.chat.drafts.load()[0];assert a['proposal'] in s.w.pending and a['kind']=='patch';assert other.read_bytes()==oldb;assert 'Poprawka czeka' in send(s,'Wznów poprawkę');assert other.read_bytes()==oldb;s.action('discard',{'id':a['proposal']});assert not s.chat.drafts.load() and not s.w.pending;res={'legacy_downgraded_and_explicit_discard':True}
  elif phase=='new2':
   assert not s.w.pending and not s.chat.drafts.load();ans=send(s,c['goal']);assert len(s.w.pending)==1 and f.read_bytes()==source;key,p=next(iter(s.w.pending.items()));assert p['text'].encode()==expected and p['exact_old']==sha(source);wire=json.loads(stored(m)[0]);assert wire['kind']=='exact_patch_draft079' and lastwire(m)==wire and s.chat.drafts.load()[0]['kind']=='patch';assert wire['proposal']==key;(x/'wire.json').write_text(json.dumps(wire,sort_keys=True));res={'exact_version_created':True,'wire_kind':wire['kind']}
  elif phase=='old3':
   wire=json.loads((x/'wire.json').read_text());key=wire['proposal'];assert stored(m) and json.loads(stored(m)[0])==wire;assert s.chat.last_anchor()['kind']=='exact_patch_draft079';assert not s.w.pending and not s.chat.drafts.load();assert held(s,key) and f.read_bytes()==source
   ans=send(s,'Wznów poprawkę');assert 'Nie ma zapisanej poprawki' in ans and not s.w.pending;assert stored(m) and json.loads(stored(m)[0])==wire and held(s,key)
   assert '42' in send(s,'Oblicz 7 razy 6');assert f.read_bytes()==source
   if c['mode']=='drift':f.write_bytes(source.replace(b'\r\n',b'\n'));assert held(s,key)
   if c['mode']=='old_clear':s.action('chat_clear',{});assert stored(m) is None
   else:assert json.loads(stored(m)[0])==wire
   res={'old_rejects_wire':True,'old_rejects_saved_id':True,'old_explicit_clear':c['mode']=='old_clear','raw_drift_in_test':c['mode']=='drift'}
  elif phase=='new3':
   wire=json.loads((x/'wire.json').read_text());key=wire['proposal'];assert not s.w.pending;before=f.read_bytes();mode=c['mode']
   # An actual separate current project with same file bytes cannot restore owner’s draft.
   foreign=x/'foreign';foreign.mkdir();(foreign/c['path']).write_bytes(before);peer=State(Workspace(foreign),m,NoModel(),False);assert not peer.w.pending;send(peer,'Wznów poprawkę');assert not peer.w.pending;assert held(peer,key);assert (foreign/c['path']).read_bytes()==before
   ans=send(s,'Wznów poprawkę')
   if mode in ('approve','cancel'):
    assert 'Poprawka czeka' in ans and s.w.pending[key]['exact_old']==sha(source) and s.w.pending[key]['text'].encode()==expected and f.read_bytes()==source
    if mode=='approve':s.action('apply',{'id':key});assert f.read_bytes()==expected
    else:send(s,'Odrzuć poprawkę');assert f.read_bytes()==source
    assert not s.w.pending and not s.chat.drafts.load() and held(s,key)
   else:
    assert not s.w.pending and held(s,key) and f.read_bytes()==before
    if mode=='drift':assert 'zmienił się' in ans and before!=source;assert stored(m);assert 'Odrzuciłem' in send(s,'Odrzuć poprawkę');assert not s.chat.drafts.load()
    else:assert 'Nie ma zapisanej poprawki' in ans and stored(m) is None
   res={'reupgrade':mode,'foreign_owner_held':True,'old_approval_rejected':True,'explicit_exact_apply':mode=='approve','cancel_no_write':mode in ('cancel','drift'),'clear_no_revival':mode=='old_clear'}
  else:raise AssertionError(phase)
  assert m.db.execute('SELECT task,lesson FROM lessons').fetchall()==[('Syntetyczna metoda','Zachowaj wpis przy migracji.')];assert other.read_bytes()==oldb
  rows.append({'id':c['id'],**res});print(c['id'],phase,'PASS')
 finally:m.db.close()
assert not calls
(OUT/("migration-"+phase+'.txt')).write_text(json.dumps({'arm':arm,'phase':phase,'rows':rows,'model_external_process_attempts':len(calls)},indent=2,ensure_ascii=False)+'\n')
