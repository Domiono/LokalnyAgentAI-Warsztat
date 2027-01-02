import http.server,http.client,threading,tempfile,json,sys
from pathlib import Path
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import fixture074 as F
class Pinned(http.client.HTTPConnection):
 def __init__(self,h,port):super().__init__('127.0.0.1',port,timeout=2);self.public=h
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):return super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
class NoModel:
 def complete(self,*a,**kw):raise AssertionError('unexpected model')
with tempfile.TemporaryDirectory() as td:
 trace=Path(td)/'trace.jsonl';trace.write_text('');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),F.Handler);sv.trace=trace;t=threading.Thread(target=sv.serve_forever,daemon=True);t.start();trans=lambda h,ip,timeout:Pinned(h,sv.server_port)
 m=Memory(':memory:');s=gui.State(Workspace(td),m,NoModel());rows=[];expect=[]
 try:
  with patch.multiple(web_search,PinnedHTTPS=trans,pinned_ip=lambda h:'93.184.216.34'),patch.multiple(public_web,PinnedHTTPS=trans,pinned_ip=lambda h:'93.184.216.34'):
   def assert_trace():
    actual=[json.loads(x) for x in trace.read_text().splitlines()];assert actual==expect,(actual,expect)
   def api(op,**data):return s.action('browser066',dict(op=op,**data))
   for c in F.CASES:
    r=None
    # Explicit search flow only for the archive case; all eight receive the
    # same genuine signed direct browser capture, not adaptive query tuning.
    if c['id']=='archive':
     r=s.action('chat_send',{'text':F.query(c),'network_ceiling071':'legacy'});a=s.chat.last_anchor() or {};expect+=F.expected(c);assert_trace()
     assert a.get('sources')==[F.url(c)],(c['id'],a,r)
    status=api('review_enable',confirmation=True);session=status['session'];entry=api('open',address=F.url(c))['entry'];expect.append([F.WEB,'/'+c['id']]);assert_trace()
    offer=api('review_pin',session=session,id=entry['id']);pin=api('review_pin_approve',session=session,token=offer['token'],display_sha=offer['display_sha'],confirmation=True)
    assert len(pin['pins'])==1 and pin['pins'][0]['url']==F.url(c)
    lowered=api('review_scope_changed072',session=session,confirmation=True,network_ceiling071='local_only');assert lowered['pins']==pin['pins']
    api('share',id=entry['id'],network_ceiling071='local_only');a=s.chat.last_anchor();assert a['kind']=='web' and a['url']==F.url(c) and not api('review_status')['enabled'];assert_trace()
    follow=None
    if c['bad']:
     follow=s.action('chat_send',{'text':'Znajdz na tej stronie "'+c['bad']+'"','network_ceiling071':'local_only'})['answer'];assert s.chat.last_anchor()==a;assert_trace()
    row={'id':c['id'],'url':F.url(c),'answer':r['answer'] if r else None,'source':a,'review':offer['preview'],'followup':follow}
    assert c['good'] in a['excerpts'] and c['good'] in offer['preview']['rows']
    if c['summary']:assert c['summary'] in a['excerpts']
    if c['bad']:
     assert c['bad'] not in json.dumps(row,ensure_ascii=False) and 'Nie znalazłem dokładnego wyrażenia w potwierdzonej zapisanej treści' in follow
    assert len(a.get('links',[]))==c['links'] and len(a.get('table_capture',{}).get('tables',[]))==c['tables']
    rows.append(row)
   done=s.action('chat_send',{'text':F.query(F.CASES[0]),'network_ceiling071':'local_only'});assert_trace();assert 'nie wysyłam publicznych' in done['answer'].lower(),done
 finally:m.db.close();sv.shutdown();sv.server_close();t.join()
 print(json.dumps({'cases':rows,'exact_trace':expect,'local_only_extra_gets':0},ensure_ascii=False,indent=2))

print("PASS actual host signed browser eight sources, 10 synthetic GET, local zero, static closed details excluded.")
