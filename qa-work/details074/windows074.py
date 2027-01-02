"""Actual token/origin-gated Bob Chromium UI, explicit signed sources only."""
import json,os,sys,tempfile
from pathlib import Path
from unittest.mock import patch
from contextlib import contextmanager
from playwright.sync_api import sync_playwright,expect
from test_browser_review071_http import Test,Fixture
import fixture074 as F
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
def dispatch(self):
 assert self.headers.get('Cookie') is None and self.headers.get('Authorization') is None
 key=(self.headers.get('Host'),self.path);self.server.trace.append(key);c=next((x for x in F.CASES if key==(F.WEB,'/'+x['id'])),None)
 assert c is not None,key
 raw=F.document(c);self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(raw)));self.send_header('Connection','close');self.end_headers();self.wfile.write(raw)
@contextmanager
def observe_owner(f):
 # SQLite belongs to the actual HTTP request thread. Read only the exact
 # committed latest pair there, after original action/stream returns.
 # No replacement answer, no check_same_thread=False or second connection.
 import turn_ceiling071
 seen=[];state=f.server.state;target=state.chat;original_action=state.action;original_run=turn_ceiling071.run
 def snapshot(kind,body):
  rows=target.db.execute("SELECT m.id,m.role,m.content,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 2").fetchall()[::-1]
  assert len(rows)==2 and rows[0][1]=='user' and rows[1][1]=='assistant' and rows[1][0]>rows[0][0]
  if seen:assert rows[0][0]>seen[-1]['pair'][-1]['id']
  seen.append({'kind':kind,'scope':body.get('network_ceiling071'),'text':body.get('text'),'pair':[{'id':i,'role':r,'content':t,'anchor':json.loads(a) if a else {}} for i,r,t,a in rows]})
 def action(name,body):
  result=original_action(name,body)
  if name=='browser066' and body.get('op')=='share':snapshot('share',body)
  return result
 def stream(chat,body,*args,**kw):
  result=original_run(chat,body,*args,**kw)
  if chat is target and callable(kw.get('progress')) and callable(kw.get('preview')):snapshot('stream',body)
  return result
 with patch.object(state,'action',action),patch.object(turn_ceiling071,'run',stream):yield seen
with tempfile.TemporaryDirectory(prefix='bob-details074-') as td:
 os.environ['BOB071_TEST_ROOT']=td;f=Test();f.setUp()
 try:
  with patch.object(Fixture,'do_GET',dispatch),observe_owner(f) as seen,sync_playwright() as pw:
   assert os.name=='nt';browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={'width':480,'height':920});errors=[];dialogs=[];external=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(dialogs.append(d.message),d.accept()));page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) and not r.url.startswith(f.url+'/') else None)
   page.goto(f.url+'/#'+f.token);expect.set_options(timeout=60000);hist=page.locator('#chat-history .bubble');expect(hist).to_have_count(0);assert not f.fixture.trace
   rows=[];wanted=[]
   def exact():assert f.fixture.trace==wanted and not external and not errors,(f.fixture.trace,wanted,external,errors)
   for c in F.CASES:
    page.locator('#turn-ceiling071').select_option('legacy');page.locator('#browser066-toggle').click();expect(page.locator('#browser066-panel')).to_be_visible();expect(page.locator('#browser066-status')).not_to_contain_text('Pracuję…')
    if page.locator('#browser071-review').get_attribute('open') is None:page.locator('#browser071-review>summary').click()
    expect(page.locator('#browser071-status')).to_have_text('Gotowe.');expect(page.locator('#browser071-enable')).to_be_enabled();page.locator('#browser071-enable').click();expect(page.locator('#browser071-live')).to_be_visible()
    page.locator('#browser066-address').fill(F.url(c));page.locator('#browser066-open').click();expect(page.locator('#browser066-current')).to_have_text(F.url(c));expect(page.locator('#browser066-text')).to_contain_text(c['good']);wanted.append((F.WEB,'/'+c['id']));exact()
    expect(page.locator('#browser071-pin')).to_be_enabled();page.locator('#browser071-pin').click();expect(page.locator('#browser071-pins input')).to_have_count(1);assert F.url(c) in dialogs[-1] and c['good'] in dialogs[-1]
    if c['bad']:assert c['bad'] not in dialogs[-1] and c['bad'] not in page.locator('#browser066-text').inner_text()
    if c['summary']:assert c['summary'] in dialogs[-1]
    scope=page.locator('#browser072-ceiling');scope.click();expect(scope).to_have_attribute('aria-pressed','true');expect(scope).to_be_enabled();page.locator('#browser066-open').click();expect(page.locator('#browser066-status')).to_contain_text('Tryb lokalny');exact()
    n=hist.count();before=len(seen);page.locator('#browser066-share').click();expect(page.locator('#chat-page')).to_be_visible();expect(hist).to_have_count(n+2);expect(hist.nth(-2)).to_have_text('Przenieś do rozmowy odczyt: '+F.url(c));expect(hist.last).to_contain_text(c['good'])
    assert len(seen)==before+1;share=seen[-1];assert share['kind']=='share' and share['scope']=='local_only' and share['pair'][0]['content']=='Przenieś do rozmowy odczyt: '+F.url(c) and c['good'] in share['pair'][1]['content'];a=share['pair'][1]['anchor'];assert a['kind']=='web' and a['url']==F.url(c) and c['good'] in a['excerpts'] and len(a.get('links',[]))==c['links'] and len(a.get('table_capture',{}).get('tables',[]))==c['tables'];assert not f.api('review_status')['enabled'];exact()
    if c['summary']:assert c['summary'] in a['excerpts']
    reply=None
    if c['bad']:
     assert c['bad'] not in json.dumps(a,ensure_ascii=False);q='Znajdz na tej stronie "'+c['bad']+'"';page.locator('#turn-ceiling071').select_option('local_only');page.locator('#chat-input').fill(q);before=len(seen);page.locator('#chat-send').click();expect(hist.last).to_contain_text('Nie znalazłem dokładnego wyrażenia w potwierdzonej zapisanej treści');expect(page.locator('#chat-send')).to_be_enabled();reply=hist.last.inner_text();assert len(seen)==before+1;follow=seen[-1];assert follow['kind']=='stream' and follow['scope']=='local_only' and follow['text']==q and follow['pair'][0]['content']==q and 'Nie znalazłem dokładnego wyrażenia w potwierdzonej zapisanej treści' in follow['pair'][1]['content'] and follow['pair'][1]['anchor']==a and c['bad'] not in follow['pair'][1]['content'] and c['bad'] not in reply;exact()
    rows.append({'id':c['id'],'url':F.url(c),'source':a,'followup':reply});page.screenshot(path=str(out/(c['id']+'.png')))
   exact();assert len(seen)==8+sum(bool(c['bad']) for c in F.CASES);data={'committed_pairs':seen,'cases':rows,'exact_trace':wanted,'local_only_extra_gets':0,'owner_reset':True,'browser':browser.version};(out/'evidence.txt').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');browser.close()
 finally:f.tearDown()
print('PASS actual Windows Chromium Bob UI signed direct eight sources, 8 synthetic GET, local zero, owner reset.')
