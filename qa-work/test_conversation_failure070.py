"""Actual State and actual localhost LocalModel transport; no outside network."""
import os,tempfile,unittest,threading,json,urllib.error
from pathlib import Path
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import gui,agent,natural_chat,goal_public_research068
from conversation_failure070 import ABSENT,UNAVAILABLE,INVALID,ORPHAN,UNBOUND,TextEngineUnavailable,TextResponseInvalid
from fixtures070 import files

class LocalServer:
 def __init__(self,status,body):
  self.calls=[]
  parent=self
  class Handler(BaseHTTPRequestHandler):
   def do_POST(self):
    raw=self.rfile.read(int(self.headers['Content-Length']));parent.calls.append(json.loads(raw))
    self.send_response(status);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body)
   def log_message(self,*_):pass
  self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
  self.worker=threading.Thread(target=self.server.serve_forever,daemon=True);self.worker.start()
  self.model=agent.LocalModel(self.server.server_port)
 def close(self):self.server.shutdown();self.server.server_close();self.worker.join()

class Tests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.dir=Path(self.temp.name);self.root=self.dir/'project';self.root.mkdir();self.orig=files();self.db=self.dir/'history.sqlite'
  for name,raw in self.orig.items():(self.root/name).write_bytes(raw)
  self.st=None
 def tearDown(self):
  if self.st:self.st.m.db.close()
  self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},self.orig)
  self.temp.cleanup()
 def open(self,model):
  if self.st:self.st.m.db.close()
  self.st=gui.State(agent.Workspace(self.root),agent.Memory(self.db),model,network=False)
  return self.st
 def send(self,text):return self.st.action('chat_send',{'text':text})
 def pair(self,user,expected):
  r=self.send(user);self.assertEqual(r['answer'],expected);h=self.st.chat.history()
  self.assertEqual([x['role'] for x in h[-2:]],['user','assistant']);self.assertEqual(h[-2]['content'],user);self.assertEqual(h[-1]['content'],expected)
  self.assertEqual(self.st.chat.last_anchor()['kind'],'interrupted_generation')
  return r
 def no_network(self):
  return patch.object(goal_public_research068,'run',side_effect=AssertionError('unexpected public research'))
 def test_real_photo_only_and_restart(self):
  self.open(gui.PhotoOnlyModel())
  with self.no_network():
   self.pair('Ułóż krótką opowieść o samotnej wyspie.',ABSENT)
   self.assertEqual(self.st.chat.history(context_only=True),[])
   self.open(gui.PhotoOnlyModel())
   self.pair('Jakie są zalety i wady tego rozwiązania?',UNBOUND)
   self.pair('Wyjaśnij mi to dokładniej, proszę.',UNBOUND)
   self.pair('Napisz wiersz o wiosennym deszczu.',ABSENT)
  self.assertEqual(len(self.st.chat.history()),8)
  self.assertEqual(self.st.chat.history(context_only=True),[])
 def test_actual_loopback_http_and_malformed(self):
  for status,body,expected in [(503,b'{"error":"unavailable"}',UNAVAILABLE),(400,b'{"error":"invalid"}',INVALID),(200,b'{broken',INVALID),(200,b'{"choices":[]}',INVALID),(200,b'{"choices":[{"message":{"content":"not a final object"}}]}',INVALID)]:
   server=LocalServer(status,body)
   try:
    self.open(server.model)
    with self.no_network():self.pair('Cześć, miło mi cię poznać.',expected)
    self.assertEqual(len(server.calls),1)
   finally:server.close()
 def test_actual_refused_loopback(self):
  server=LocalServer(200,b'{}');model=server.model;server.close()
  self.open(model)
  with self.no_network():self.pair('Opowiedz historyjkę o lesie.',UNAVAILABLE)
 def test_valid_model_after_interruption(self):
  self.open(gui.PhotoOnlyModel());self.pair('Napisz krótki wiersz o księżycu.',ABSENT)
  good='{\"name\":\"final\",\"arguments\":{\"text\":\"Miło cię słyszeć.\"}}'
  server=LocalServer(200,json.dumps({'choices':[{'message':{'content':good}}]}).encode())
  try:
   self.open(server.model)
   with self.no_network():
    r=self.send('Cześć, miło mi cię poznać.');self.assertEqual(r['answer'],'Miło cię słyszeć.')
   used=server.calls[0]['messages']
   self.assertFalse(any('księżycu' in x['content'] for x in used));self.assertIsNone(self.st.chat.last_anchor())
  finally:server.close()
 def test_explicit_new_web_and_local_tools(self):
  self.open(gui.PhotoOnlyModel());self.pair('Napisz list do przyjaciela.',ABSENT)
  # This is a route spy, not actual public source verification. No external
  # communication; exactly one scoped requested topic reaches the provider.
  with patch.object(goal_public_research068,'run',return_value=('Testowy niepotwierdzony odczyt.',None)) as web:
   r=self.send('Przeszukaj internet w sprawie dokumentacji PostgreSQL.')
   self.assertEqual(web.call_count,1);self.assertIn('PostgreSQL',web.call_args.args[1])
  self.pair('Napisz wiersz o górach.',ABSENT)
  with self.no_network():
   r=self.send('Sprawdź strukturę CSV w pliku Tabela.csv');self.assertIn('CSV:',r['answer'])
 def test_implicit_standalone_topic_after_interruption(self):
  self.open(gui.PhotoOnlyModel());self.pair('Opowiedz bajkę o chmurze.',ABSENT)
  with patch.object(goal_public_research068,'run',return_value=('Testowy niepotwierdzony odczyt.',None)) as web:
   self.send('Co to jest PostgreSQL?');self.assertEqual(web.call_count,1);self.assertIn('postgresql',web.call_args.args[1].lower())
 def test_unexpected_error_is_not_engine_failure(self):
  class Broken:
   text_available=True
   def complete(self,*_):raise RuntimeError('synthetic unrelated program error')
  self.open(Broken())
  with self.no_network():
   with self.assertRaisesRegex(RuntimeError,'unrelated program error'):self.send('Cześć, miło mi cię poznać.')
   self.assertEqual(self.st.chat.history()[-1]['role'],'user')
   self.open(gui.PhotoOnlyModel())
   self.pair('Co wynika z tego?',UNBOUND)
   h=self.st.chat.history();self.assertEqual(h[-3]['content'],ORPHAN);self.assertEqual(self.st.chat.history(context_only=True),[])
 def test_valid_writing_actual_loopback(self):
  server=LocalServer(200,json.dumps({'choices':[{'message':{'content':'Nad lasem wschodzi słońce.'},'finish_reason':'stop'}]}).encode())
  try:
   self.open(server.model)
   with self.no_network():r=self.send('Ułóż krótką opowieść o lesie.');self.assertEqual(r['answer'],'Nad lasem wschodzi słońce.')
   self.assertEqual(self.st.chat.last_anchor()['kind'],'writing');self.assertEqual(len(server.calls),1)
  finally:server.close()
 def test_no_old_topic_reuse_or_private_reference(self):
  self.open(gui.PhotoOnlyModel())
  with self.no_network():
   r=self.send('Sprawdź strukturę CSV w pliku Tabela.csv');self.assertIn('CSV:',r['answer'])
   self.pair('Ułóż historyjkę o nocnym pociągu.',ABSENT)
   self.pair('Wyszukaj w internecie',UNBOUND)
   self.pair('Przeszukaj internet o tym projekcie',UNBOUND)
   self.pair('Jakie są jego wady?',UNBOUND)
   private='Wyjaśnij to, mój PESEL 00000000000'
   out=self.send(private);self.assertEqual(out['answer'],UNBOUND)
   self.assertNotIn(private,' '.join(x['content'] for x in self.st.chat.history()))
   self.assertEqual(self.st.chat.history()[-2]['content'],'[Pominięto prywatny zakres]')
   self.assertTrue(any(x['role']=='assistant' for x in self.st.chat.history(context_only=True)))
 def test_quoted_standalone_topic(self):
  self.open(gui.PhotoOnlyModel());self.pair('Opowiedz historyjkę o chmurze.',ABSENT)
  with patch.object(goal_public_research068,'run',return_value=('Testowy niepotwierdzony odczyt.',None)) as web:
   self.send('Co to jest „Python”?');self.assertEqual(web.call_count,1);self.assertIn('Python',web.call_args.args[1])
if __name__=='__main__':unittest.main(verbosity=2)
