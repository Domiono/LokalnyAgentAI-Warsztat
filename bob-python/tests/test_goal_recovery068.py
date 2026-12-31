"""Independent real process/HTTP recovery, exact final 0.67+staged contract."""
import json,os,socket,sqlite3,subprocess,sys,tempfile,time,unittest,urllib.request
from contextlib import closing
from pathlib import Path
from goal_flow_fixture068 import FILES
ROOT=Path(__file__).resolve().parents[1]
TASK='Sprawdź pliki Obraz.png i Dzwiek.wav'
CHILD=r'''
import json,os,sys,time
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
import gui,goal_flow068 as goal,goal_read_runner068 as store,natural_read_plan066 as legacy
root=Path(os.environ['QA_ROOT']);mode=sys.argv[1]
state=State(Workspace(root/'project'),Memory(str(root/'memory.sqlite')),PhotoOnlyModel());chat=state.chat
original=legacy.step_report
def record(chat,step):
 with (root/'reads.txt').open('a') as f:f.write(step[1][0][0]+'\n')
 return original(chat,step)
legacy.step_report=record
save=store.ChatStore.save
def after_save(self,raw):
 save(self,raw);row=json.loads(raw)
 if mode=='crash' and row['phase']=='done':os._exit(73)
 if mode=='server' and row['phase']=='ready' and row['next']==1 and not (root/'stop-marker').exists():
  (root/'stop-marker').touch();time.sleep(.65)
store.ChatStore.save=after_save
try:
 if mode=='crash':chat.send('Sprawdź pliki Obraz.png i Dzwiek.wav');raise AssertionError('must exit')
 elif mode=='replay':
  def no_read(*args):raise AssertionError('completed checkpoint must not read')
  legacy.step_report=no_read
  status=chat.send('I jak idzie?')['answer'];assert 'Odczytałem zapis postępu' in status and '2/2 kroków' in status,status
  out=chat.send('Wznów plan');print(json.dumps(out,ensure_ascii=False),flush=True)
 elif mode=='wrong':
  state.something_unused=True
  # Separate valid project, same persisted memory; hold before any read.
  state.chat.s.w=Workspace(root/'other')
  out=chat.send('Wznów plan');print(json.dumps(out,ensure_ascii=False),flush=True)
 elif mode=='server':gui.serve(state,no_browser=True)
finally:
 try:state.m.db.close()
 except Exception:pass
'''
class Recovery(unittest.TestCase):
 def fixture(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);root=Path(td.name);p=root/'project';p.mkdir();(root/'other').mkdir()
  for n in ('Obraz.png','Dzwiek.wav'):(p/n).write_bytes(FILES[n]);(root/'other'/n).write_bytes(FILES[n])
  env={**os.environ,'HOME':td.name,'USERPROFILE':td.name,'QA_ROOT':td.name};return root,env
 def cp(self,root):
  with closing(sqlite3.connect(root/'memory.sqlite')) as db:return json.loads(db.execute("SELECT value FROM chat_options WHERE name='local_goal_checkpoint068'").fetchone()[0])
 def test_completed_checkpoint_survives_actual_exit_before_final_chat(self):
  root,env=self.fixture();proc=subprocess.run([sys.executable,'-c',CHILD,'crash'],cwd=ROOT,env=env,capture_output=True,text=True,timeout=30);self.assertEqual(proc.returncode,73,proc.stderr)
  old=self.cp(root);self.assertEqual(old['phase'],'done');self.assertEqual(old['next'],2)
  with closing(sqlite3.connect(root/'memory.sqlite')) as db:self.assertEqual(db.execute('SELECT role FROM chat_messages ORDER BY id DESC LIMIT 1').fetchone()[0],'user')
  self.assertEqual((root/'reads.txt').read_text().splitlines(),['png','wav'])
  (root/'project/Obraz.png').write_bytes(b'changed source after completed read')
  proc=subprocess.run([sys.executable,'-c',CHILD,'replay'],cwd=ROOT,env=env,capture_output=True,text=True,timeout=30);self.assertEqual(proc.returncode,0,proc.stderr);answer=json.loads(proc.stdout)['answer']
  self.assertIn('Odzyskałem zapisane wyniki',answer);self.assertIn('Nie powtarzałem żadnego kroku',answer);self.assertIn('2/2 ma odczyt',answer);self.assertIn(old['reports'][0]['result']['message'],answer);self.assertEqual(self.cp(root),old);self.assertEqual((root/'reads.txt').read_text().splitlines(),['png','wav'])
  proc=subprocess.run([sys.executable,'-c',CHILD,'wrong'],cwd=ROOT,env=env,capture_output=True,text=True,timeout=30);self.assertEqual(proc.returncode,0,proc.stderr);self.assertNotIn('Odzyskałem',json.loads(proc.stdout)['answer']);self.assertEqual(self.cp(root),old);self.assertEqual((root/'reads.txt').read_text().splitlines(),['png','wav'])
  print('Actual process exit after completed checkpoint before assistant commit: exact historical report recovered, no tools/attempt/state changes; wrong project held')
 def test_actual_http_disconnect_preserves_first_verified_result(self):
  root,env=self.fixture();p=subprocess.Popen([sys.executable,'-c',CHILD,'server'],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  try:
   url=p.stdout.readline().strip().split('adres: ',1)[1];base,token=url.split('/#',1);port=int(base.rsplit(':',1)[1]);body=json.dumps({'text':TASK}).encode()
   with socket.create_connection(('127.0.0.1',port),timeout=10) as sock:
    sock.sendall(f'POST /api/chat_stream HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nContent-Type: application/json\r\nX-Agent-Token: {token}\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n'.encode()+body)
    t=time.monotonic()+15
    while not (root/'stop-marker').exists() and time.monotonic()<t:time.sleep(.02)
    self.assertTrue((root/'stop-marker').exists());sock.shutdown(socket.SHUT_RDWR)
   def post(path,data):
    req=urllib.request.Request(base+'/api/'+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','X-Agent-Token':token},method='POST')
    with urllib.request.urlopen(req,timeout=20) as response:return response.read().decode()
   snap=json.loads(post('chat_history',{}));self.assertIn('1/2 ma odczyt',snap['history'][-1]['content']);first=self.cp(root);self.assertEqual(first['phase'],'paused');self.assertEqual(first['next'],1);self.assertEqual((root/'reads.txt').read_text().splitlines(),['png'])
   rows=[json.loads(line) for line in post('chat_stream',{'text':'Wznów plan'}).splitlines()];out=next(x['result'] for x in rows if 'result' in x);self.assertIn('2/2 ma odczyt',out['answer']);final=self.cp(root);self.assertEqual(final['phase'],'done');self.assertEqual(final['reports'][0],first['reports'][0]);self.assertEqual((root/'reads.txt').read_text().splitlines(),['png','wav'])
   post('close',{});p.communicate(timeout=10);self.assertEqual(p.returncode,0)
   print('Actual localhost HTTP disconnect after first verified result: persisted prefix, explicit resume only WAV suffix, no model/network calls')
  finally:
   if p.poll() is None:p.terminate();p.communicate(timeout=10)
if __name__=='__main__':unittest.main()
