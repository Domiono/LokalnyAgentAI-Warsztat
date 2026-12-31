"""Actual loopback abort during owned temporary model completion; no real weights."""
import ast,json,os,socket,sqlite3,subprocess,sys,tempfile,time,unittest,urllib.request
from contextlib import closing
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TASK='Zmien plik example.py: funkcja label ma zwracac nazwe malymi literami. Zachowaj nazwe funkcji.'
class InferenceStop(unittest.TestCase):
 def test_actual_owned_process_cancellation_and_next_profile_checkpoint(self):
  tree=ast.parse((ROOT/'browser_coder_inference068.py').read_text());server=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SERVER' for t in n.targets))
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td,'BOB_QA_ROOT':td};p=subprocess.Popen([sys.executable,'-c',server],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
   try:
    url=p.stdout.readline().strip().split('adres: ',1)[1];base,token=url.split('/#',1);port=int(base.rsplit(':',1)[1]);body=json.dumps({'text':TASK}).encode()
    with socket.create_connection(('127.0.0.1',port),timeout=10) as sock:
     sock.sendall(f'POST /api/chat_stream HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nContent-Type: application/json\r\nX-Agent-Token: {token}\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n'.encode()+body)
     until=time.monotonic()+20
     while not (d/'blocked-coder').exists() and time.monotonic()<until:time.sleep(.03)
     self.assertTrue((d/'blocked-coder').exists(), 'actual model completion never reached')
     pid=int((d/'blocked-coder').read_text());status=Path(f'/proc/{pid}/status');rss=None
     if status.is_file():
      rss=next((x.strip() for x in status.read_text().splitlines() if x.startswith('VmRSS:')),None)
     start=time.monotonic();sock.shutdown(socket.SHUT_RDWR)
    def post(path,data):
     req=urllib.request.Request(base+'/api/'+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','X-Agent-Token':token},method='POST')
     with urllib.request.urlopen(req,timeout=30) as resp:return resp.read().decode()
    snap=json.loads(post('chat_history',{}));elapsed=time.monotonic()-start
    self.assertIn('Zatrzymałem lokalny model programowania',snap['history'][-1]['content']);self.assertLess(elapsed,6)
    with closing(sqlite3.connect(d/'memory.sqlite')) as db:
     marker=db.execute('SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1').fetchone()[0];self.assertEqual(json.loads(marker)['kind'],'interrupted_generation')
     saved=db.execute("SELECT value FROM chat_options WHERE name='local_goal_checkpoint068'").fetchone()[0];self.assertEqual(saved,(d/'verified-before.json').read_text(encoding='utf-8'));self.assertEqual(json.loads(saved)['phase'],'done');self.assertEqual(json.loads(saved)['next'],2)
    self.assertEqual((d/'project/example.py').read_text(),'def label(name):\n    return name.upper()\n')
    def stream(text):return next(x['result'] for x in map(json.loads,post('chat_stream',{'text':text}).splitlines()) if 'result' in x)
    self.assertIn('QA gotowa odpowiedź',stream('Napisz opis: Drugie pytanie testowe.')['answer']);(d/'allow-code').touch()
    self.assertIn('Przygotowałem poprawkę',stream(TASK)['answer']);post('close',{})
    out,err=p.communicate(timeout=20);self.assertEqual(p.returncode,0,err);self.assertIn('PROCESSES_STOPPED',out)
    rows=[json.loads(line) for line in (d/'processes.jsonl').read_text().splitlines()];self.assertEqual([x['role'] for x in rows],['qwen-coder-3b.gguf','bielik-15b-chat.gguf','qwen-coder-3b.gguf']);requests=[json.loads(line) for line in (d/'requests.jsonl').read_text().splitlines()];self.assertEqual([x['role'] for x in requests],['qwen-coder-3b.gguf','bielik-15b-chat.gguf','qwen-coder-3b.gguf']);self.assertEqual(len(set(x['pid'] for x in rows)),3)
    with closing(sqlite3.connect(d/'memory.sqlite')) as db:self.assertEqual(db.execute("SELECT value FROM chat_options WHERE name='local_goal_checkpoint068'").fetchone()[0],(d/'verified-before.json').read_text(encoding='utf-8'))
    print(f'Actual blocking localhost completion cancelled in {elapsed:.3f}s (vs synthetic 120s blocked); exact child reaped before next profile; prior verified checkpoint bytes unchanged; no source writes or replay; synthetic child {rss or "RSS not measured on this host"}')
   finally:
    if p.poll() is None:p.terminate();p.communicate(timeout=10)
if __name__=='__main__':unittest.main()
