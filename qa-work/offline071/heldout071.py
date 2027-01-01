"""Fresh varied 071 host-scope cases; real State with no outside packets."""
import pathlib,tempfile,copy,unittest,socket
from unittest.mock import patch
import gui,agent,turn_ceiling071 as cap
from fixtures070 import files
class Fresh(unittest.TestCase):
 def test_varied_requests_and_context_correction(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td);root=p/'project';root.mkdir();original=files();original['counter.py']=b'count=1\n'
   for n,b in original.items():(root/n).write_bytes(b)
   state=gui.State(agent.Workspace(root),agent.Memory(p/'h.sqlite'),gui.PhotoOnlyModel(),network=True)
   state.w.propose('counter.py','count=2\n');pending=copy.deepcopy(state.w.pending)
   old=socket.getaddrinfo;old_conn=socket.create_connection;calls=[]
   def dns(host,*a,**k):
    if host=='127.0.0.1':return old(host,*a,**k)
    calls.append(('dns',host));return [(socket.AF_INET,socket.SOCK_STREAM,6,'',('93.184.216.34',443))]
   def connect(addr,*a,**k):
    if addr[0]=='127.0.0.1':return old_conn(addr,*a,**k)
    calls.append(('connect',addr[0]));raise OSError('synthetic cut')
   def send(q,m='local_only'):
    return state.action('chat_send',{'text':q,'network_ceiling071':m})
   try:
    with patch.object(socket,'getaddrinfo',dns),patch.object(socket,'create_connection',connect):
     for q in (
      'Czym jest izolacja galwaniczna?', 
      'Otwórz https://www.w3.org/standards/',
      'Przeszukaj internet o publicznych standardach W3C.',
      'Wyszukaj w GitHubie godot',
      'Wyszukaj w Wikipedii dyfuzja',
      'Napisz krótkie opowiadanie o wróblu.',
      'Jednak nie ten temat. Czym jest termometr?',
      'Zrób realistyczne zdjęcie domu.',
     ):
      result=send(q);self.assertEqual(result['network_ceiling071'],'local_only');self.assertEqual(calls,[],q)
     self.assertEqual(pending,state.w.pending)
     # Typed effect restriction applies even to attempted direct model tool call.
     with cap.scope(cap.Mode.LOCAL_ONLY):
      with self.assertRaisesRegex(ValueError,'Narzędzie niedostępne'):state.agent.call('github_repo',{'owner':'synthetic','repo':'example'})
     # Later explicit online turn is an independent user decision; no sticky mode.
     r=send('Wyszukaj w Wikipedii dyfuzja','legacy');self.assertEqual(r['network_ceiling071'],'legacy');self.assertTrue(calls)
     n=len(calls);r=send('Sprawdź strukturę CSV w pliku Tabela.csv');self.assertIn('CSV:',r['answer']);self.assertEqual(len(calls),n)
     self.assertEqual(pending,state.w.pending)
   finally:state.m.db.close()
   self.assertEqual(original,{f.name:f.read_bytes() for f in root.iterdir()})
if __name__=='__main__':unittest.main(verbosity=2)
