"""Actual State and lower transport, no model, fixture-only public network."""
import http.server,http.client,threading,tempfile,json,os
from pathlib import Path
from unittest.mock import patch
import gui,web_search,public_web,research_basis069 as B
from agent import Workspace,Memory
import fixture074 as F
class Pinned(http.client.HTTPConnection):
 def __init__(self,h,port):super().__init__('127.0.0.1',port,timeout=2);self.public=h
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):return super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
class NoModel:
 text_available=False
 def complete(self,*a,**kw):raise AssertionError('unexpected model')
def pairs(a,text):return [(i,v,row['url']) for i,v,row in B.visible(a,text)]
def records(s,observed,mode):
 expected=[];proof=[]
 def send(q,scope='local_only'):
  r=s.action('chat_send',{'text':q,'network_ceiling071':scope});assert r['history'][-2]['content']==q and r['history'][-1]['content']==r['answer'];return r
 for c in F.CASES:
  r=send(F.query(c),'legacy');a=s.chat.last_anchor();expected+=F.expected(c);assert observed()==expected,(c['id'],observed(),expected)
  assert a['sources']==F.urls(c) and a['goal_public068']['last_step']['status']=='verified'
  initial=pairs(a,r['answer']);assert [(v,u) for _,v,u in initial]==[(x['quote'],x['url']) for x in c['sources']],(c['id'],r['answer'],initial)
  assert 'DECOY-775' not in json.dumps(a,ensure_ascii=False)
  if c['before']:
   prev=send(c['before']);assert 'Daty deklarowane' in prev['answer'] and not pairs(a,prev['answer']) and observed()==expected
  certainty=send(c['certainty']);assert 'To potwierdzenie odczytu, nie automatycznie prawdziwości twierdzeń.' in certainty['answer'];assert s.chat.last_anchor()['read_sources']==a['read_sources'] and observed()==expected
  basis=send(c['basis']);assert s.chat.last_anchor()['read_sources']==a['read_sources'] and observed()==expected
  found=pairs(s.chat.last_anchor(),basis['answer']);want=initial if mode=='candidate' and c['expect']=='retain' else []
  assert found==want,(c['id'],found,want,basis['answer'])
  assert (B.BASE if want else B.HOLD) in basis['answer']
  assert ('DECOY-775' not in certainty['answer'] and 'DECOY-775' not in basis['answer'])
  proof.append({'id':c['id'],'initial':initial,'returned':found,'certainty':certainty['answer'],'basis':basis['answer'],'anchor':a})
  if c['id']=='assembly':
   x=send('Oblicz 7+5*2');assert '= 17' in x['answer'];assert observed()==expected
   old=send('Pokaz odczyt zrodla S1');assert 'Najpierw zadaj pytanie' in old['answer'] and not any(z['quote'] in old['answer'] for z in c['sources']);assert observed()==expected
   proof[-1]['unrelated_hold']=True
 s.action('chat_clear',{})
 assert s.chat.last_anchor() is None
 stale=send('Pokaz odczyt zrodla S1');assert 'Najpierw zadaj pytanie' in stale['answer'] and not any(z['quote'] in stale['answer'] for c in F.CASES for z in c['sources']);assert observed()==expected
 return {'cases':proof,'exact_trace':expected,'local_only_extra_gets':0,'history_reset_held':True,'unrelated_hold':True,'mode':mode}
def main():
 with tempfile.TemporaryDirectory() as td:
  d=Path(td);trace=d/'trace';trace.write_text('');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),F.Handler);sv.trace=trace;t=threading.Thread(target=sv.serve_forever,daemon=True);t.start();trans=lambda h,ip,timeout:Pinned(h,sv.server_port)
  m=Memory(':memory:');s=gui.State(Workspace(d),m,NoModel())
  try:
   with patch.multiple(web_search,PinnedHTTPS=trans,pinned_ip=lambda h:'93.184.216.34'),patch.multiple(public_web,PinnedHTTPS=trans,pinned_ip=lambda h:'93.184.216.34'):
    data=records(s,lambda:[json.loads(x) for x in trace.read_text().splitlines()],os.environ.get('MODE','candidate'))
   print(json.dumps(data,ensure_ascii=False,indent=2))
  finally:m.db.close();sv.shutdown();sv.server_close();t.join()
if __name__=='__main__':main()
