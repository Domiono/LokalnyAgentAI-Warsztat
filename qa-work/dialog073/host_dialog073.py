"""Actual candidate State and real localhost search/body reader, exact frozen new corpus."""
import http.server,http.client,threading,tempfile,json
from pathlib import Path
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import fixture073 as F
class Pinned(http.client.HTTPConnection):
 def __init__(self,h,port):super().__init__('127.0.0.1',port,timeout=2);self.public=h
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):return super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
class NoModel:
 def complete(self,*a,**kw):raise AssertionError('unexpected model')
with tempfile.TemporaryDirectory() as td:
 trace=Path(td)/'trace.jsonl';trace.write_text('');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),F.Handler);sv.trace=trace;t=threading.Thread(target=sv.serve_forever,daemon=True);t.start();trans=lambda h,ip,timeout:Pinned(h,sv.server_port)
 m=Memory(':memory:');s=gui.State(Workspace(td),m,NoModel())
 rows=[];expect=[]
 try:
  with patch.multiple(web_search,PinnedHTTPS=trans,pinned_ip=lambda h:'93.184.216.34'),patch.multiple(public_web,PinnedHTTPS=trans,pinned_ip=lambda h:'93.184.216.34'):
   for c in F.CASES:
    q=F.query(c);r=s.action('chat_send',{'text':q,'network_ceiling071':'legacy'});a=s.chat.last_anchor() or {};expect+=F.expected(c);observed=[json.loads(x) for x in trace.read_text().splitlines()]
    assert observed==expect,(c['id'],observed,expect)
    assert c['good'] in r['answer'] and (not c['bad'] or c['bad'] not in r['answer']),r['answer']
    assert a['sources']==[F.url(c)] and a['goal_public068']['last_step']['status']=='verified',a
    data=a['read_sources'][0];serialized=json.dumps(data,ensure_ascii=False)
    assert not c['bad'] or c['bad'] not in serialized,serialized
    if c['id']=='certificate':assert not data.get('links') and not data.get('table_capture',{}).get('tables')
    if c['id']=='ordinary':assert data.get('links') and data.get('table_capture',{}).get('tables')
    rows.append({'id':c['id'],'url':F.url(c),'answer':r['answer'],'source':data})
   done=s.action('chat_send',{'text':F.query(F.CASES[0]),'network_ceiling071':'local_only'});assert [json.loads(x) for x in trace.read_text().splitlines()]==expect
   assert 'nie wysyłam publicznych' in done['answer'].lower(),done
   # Actual signed visible owner captures both closed and ordinary pages;
   # share cached evidence then exercise existing local citation retrieval.
   direct=[]
   def api(op,**data):return s.action('browser066',dict(op=op,**data))
   def assert_trace():assert [json.loads(x) for x in trace.read_text().splitlines()]==expect
   for slug in ('certificate','ordinary'):
    c=next(x for x in F.CASES if x['id']==slug)
    status=api('review_enable',confirmation=True);session=status['session']
    entry=api('open',address=F.url(c))['entry'];expect.append([F.WEB,'/'+slug]);assert_trace()
    offer=api('review_pin',session=session,id=entry['id'])
    assert c['good'] in offer['preview']['rows']
    if c['bad']:assert c['bad'] not in json.dumps(offer['preview'],ensure_ascii=False)
    pin=api('review_pin_approve',session=session,token=offer['token'],display_sha=offer['display_sha'],confirmation=True)
    assert len(pin['pins'])==1 and pin['pins'][0]['url']==F.url(c)
    lowered=api('review_scope_changed072',session=session,confirmation=True,network_ceiling071='local_only')
    assert lowered['pins']==pin['pins']
    try:api('open',address=F.url(c),network_ceiling071='local_only');raise AssertionError('local re-read executed')
    except ValueError:pass
    assert_trace()
    api('share',id=entry['id'],network_ceiling071='local_only');a=s.chat.last_anchor()
    assert a['kind']=='web' and a['url']==F.url(c) and c['good'] in a['excerpts']
    assert not api('review_status')['enabled'];assert_trace()
    if slug=='certificate':
     assert not a.get('links') and not a.get('table_capture',{}).get('tables') and 'ART-661' not in json.dumps(a,ensure_ascii=False)
     for q,marker in [('Znajdz na tej stronie "ART-661"','Nie znalazłem dokładnego wyrażenia w potwierdzonej zapisanej treści'),('Znajdz na tej stronie "Merdol nie"','Dokładne wyrażenie w rzeczywiście zapisanej treści')]:
      follow=s.action('chat_send',{'text':q,'network_ceiling071':'local_only'});assert marker in follow['answer'],follow
      assert ('ART-661' not in follow['answer']) and s.chat.last_anchor()==a
      if 'Merdol nie' in q:assert c['good'] in follow['answer']
      assert_trace()
    else:assert len(a['links'])==1 and len(a['table_capture']['tables'])==1
    direct.append({'id':slug,'url':F.url(c),'source':a})
 finally:m.db.close();sv.shutdown();sv.server_close();t.join()
 print(json.dumps({'cases':rows,'exact_trace':expect,'local_only_extra_gets':0,'direct':direct,'local_followups':2},ensure_ascii=False,indent=2))
