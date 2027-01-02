"""Actual authenticated HTTP + optional Chromium new conditional revision action."""
import os,sys,time,json,hashlib
from unittest.mock import patch
from test_browser_review071_http import Test,Fixture
import ui_revision_fixture071 as F

def unauthorized(f,op,**data):
 import http.client
 raw=json.dumps(dict(op=op,**data)).encode()
 c=http.client.HTTPConnection('127.0.0.1',f.server.server_port,timeout=20)
 before=f.api('review_status');trace=list(f.fixture.trace)
 try:
  c.request('POST','/api/browser066',headers={'Content-Type':'application/json','Content-Length':str(len(raw)),'X-Agent-Token':'wrong','Origin':f.url})
  r=c.getresponse();assert r.status==403 and json.loads(r.read())=={'error':'Brak dostępu.'}
 finally:c.close()
 try:f.api(op,auth_token='wrong',expected=403,**data)
 except ConnectionAbortedError as e:
  if sys.platform!='win32' or getattr(e,'winerror',None)!=10053:raise
  print('FULL_UNAUTHORIZED_POST_TRANSPORT_ABORT WinError 10053; header-only 403 observed; verify state unchanged',flush=True)
 assert f.api('review_status')==before and list(f.fixture.trace)==trace
def trace(f):return [list(x) for x in f.fixture.trace]
def check_body(b):
 assert b['kind']=='browser_same_url_revision071_HOLD' and b['before']['url']==b['after']['url']==F.URL and all(b[k] is False for k in ('network_attempted','truth_verified','complete_page_verified','independent_sources_confirmed'))
 assert b['before']['raw_sha']==hashlib.sha256(F.PAGES[0]).hexdigest() and b['after']['raw_sha']==hashlib.sha256(F.PAGES[1]).hexdigest() and b['before']['captured_ms']<b['after']['captured_ms'] and b['same_body_bytes'] is False
 assert b['criteria'][0]['state']=='observed_measure_changed' and b['criteria'][0]['before'][0]['context']==F.OLD and b['criteria'][0]['after'][0]['context']==F.NEW and '90 kg' not in json.dumps(b,ensure_ascii=False)
def actual_http():
 f=Test();f.setUp()
 try:
  with patch.object(Fixture,'do_GET',F.dispatch):
   f.api('review_enable',confirmation=True);assert f.api('review_status')['revision_pin071'] is None
   a=f.open(F.URL);p=f.pin(a)['pins'][0];assert f.api('review_status')['revision_pin071'] is None and trace(f)==F.EXPECTED[:1];time.sleep(.02)
   z=f.open(F.URL);assert z['id']!=a['id'] and trace(f)==F.EXPECTED;assert f.api('review_status')['revision_pin071']==p['receipt_id'];f.api('review_pin',id=z['id'],expected=400)
   d={'id':z['id'],'pin_id':p['receipt_id'],'question':F.QUESTION,'phrase':'','before':F.BEFORE,'unit':F.UNIT,'after':F.AFTER};unauthorized(f,'review_revision_prepare',**d);f.api('review_revision_prepare',expected=400,**{**d,'id':a['id']});plan=f.api('review_revision_prepare',network_ceiling071='local_only',**d);assert plan['plan']['network_required'] is False and trace(f)==F.EXPECTED
   f.api('review_revision_run',expected=400,token=plan['token'],plan_sha=plan['plan_sha'],confirmation=False,network_ceiling071='local_only');r=f.api('review_revision_run',token=plan['token'],plan_sha=plan['plan_sha'],confirmation=True,network_ceiling071='local_only');check_body(r['result']);assert r['pins']==[p] and trace(f)==F.EXPECTED;f.api('review_revision_run',expected=400,token=plan['token'],plan_sha=plan['plan_sha'],confirmation=True,network_ceiling071='local_only');assert f.api('review_status',network_ceiling071='local_only')['result']==r['result'];assert f.api('view')['entry']==z and trace(f)==F.EXPECTED
   back=f.api('back',id=z['id'],network_ceiling071='local_only');assert back['entry']==a and f.api('review_status')['revision_pin071'] is None;assert trace(f)==F.EXPECTED;print('ACTUAL_HTTP_TRACE='+json.dumps(trace(f)));print('ACTUAL_HTTP_RESULT='+json.dumps(r['result'],ensure_ascii=False));print('PASS authenticated local HTTP conditional same-URL review, exact old/current signed rows, local-only no GET, replay held, unchanged pins/history.')
 finally:f.tearDown()

def actual_browser():
 from playwright.sync_api import sync_playwright,expect
 f=Test();f.setUp()
 try:
  with patch.object(Fixture,'do_GET',F.dispatch),sync_playwright() as p:
   opts={'headless':True}
   if os.getenv('BOB071_CHROMIUM'):opts.update(executable_path=os.environ['BOB071_CHROMIUM'],args=['--no-sandbox','--disable-dev-shm-usage'])
   b=p.chromium.launch(**opts);page=b.new_page();errors=[];dialogs=[];accept=[True];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(dialogs.append(d.message),d.accept() if accept[0] else d.dismiss()));page.goto(f.url+'/#'+f.token)
   page.locator('#browser066-toggle').click();expect(page.locator('#browser066-status')).not_to_contain_text('Pracuję…');page.locator('#browser071-review>summary').click();expect(page.locator('#browser071-status')).to_have_text('Gotowe.');page.locator('#browser071-enable').click();expect(page.locator('#browser071-live')).to_be_visible();button=page.locator('#browser071-revision');expect(button).to_be_hidden()
   page.locator('#browser066-address').fill(F.URL);page.locator('#browser066-open').click();expect(page.locator('#browser066-text')).to_contain_text(F.OLD);expect(page.locator('#browser071-pin')).to_be_enabled();page.locator('#browser071-pin').click();expect(page.locator('#browser071-pins input')).to_have_count(1);expect(button).to_be_hidden();assert trace(f)==F.EXPECTED[:1];time.sleep(.03)
   page.locator('#browser066-open').click();expect(page.locator('#browser066-text')).to_contain_text(F.NEW);expect(button).to_be_visible();assert trace(f)==F.EXPECTED
   scope=page.locator('#browser072-ceiling');expect(scope).to_have_text('WWW: standardowo');expect(page.locator('#browser066-visual')).to_be_visible()
   scope.click();expect(scope).to_have_attribute('aria-pressed','true');expect(scope).to_be_enabled();expect(page.locator('#chat-page')).to_be_hidden();expect(page.locator('#turn-ceiling071')).to_have_value('local_only');expect(button).to_be_visible();expect(page.locator('#browser066-visual')).to_be_hidden();assert trace(f)==F.EXPECTED
   for field,v in [('question',F.QUESTION),('before',F.BEFORE),('unit',F.UNIT),('after',F.AFTER)]:page.locator('#browser071-'+field).fill(v)
   accept[0]=False
   with page.expect_event('dialog',predicate=lambda d:'Porównać dwa zachowane odczyty' in d.message):button.click()
   expect(page.locator('#browser071-status')).to_have_text('Gotowe.');assert 'Porównać dwa zachowane odczyty' in dialogs[-1] and hashlib.sha256(F.PAGES[0]).hexdigest()[:12] in dialogs[-1] and hashlib.sha256(F.PAGES[1]).hexdigest()[:12] in dialogs[-1] and trace(f)==F.EXPECTED;expect(page.locator('#browser071-result')).to_have_text('')
   accept[0]=True
   with page.expect_event('dialog',predicate=lambda d:'Porównać dwa zachowane odczyty' in d.message):button.click()
   result=page.locator('#browser071-result');expect(result).to_contain_text('różne odczytane wartości w tym samym opisie');expect(result).to_contain_text(F.OLD);expect(result).to_contain_text(F.NEW);expect(result).to_contain_text('Nie potwierdzono prawdziwości ani kompletnej zmiany strony.');assert '90 kg' not in result.inner_text() and trace(f)==F.EXPECTED and not errors,errors;check_body(f.api('review_status',network_ceiling071='local_only')['result']);expect(page.locator('#browser071-pins input')).to_have_count(1)
   page.locator('#browser066-open').click();expect(page.locator('#browser066-status')).to_contain_text('Tryb lokalny');assert trace(f)==F.EXPECTED
   scope.click();expect(scope).to_have_attribute('aria-pressed','false');expect(scope).to_be_enabled();expect(page.locator('#browser066-visual')).to_be_visible();expect(button).to_be_visible();assert trace(f)==F.EXPECTED
   scope.click();expect(scope).to_have_attribute('aria-pressed','true');expect(scope).to_be_enabled();expect(page.locator('#browser066-visual')).to_be_hidden();expect(button).to_be_visible();assert trace(f)==F.EXPECTED
   page.locator('#browser066-back').click();expect(page.locator('#browser066-text')).to_contain_text(F.OLD);expect(button).to_be_hidden();assert trace(f)==F.EXPECTED;b.close();print('ACTUAL_BROWSER_TRACE='+json.dumps(trace(f)));print('PASS actual Windows Chromium same-owner visible local-only scope toggle, exact historical old/new citations and no extra GET, explicit widening/lowering without automatic request, preserved browser history and blocked visual/new read.')
 finally:f.tearDown()
if __name__=='__main__':
 actual_http()
 if '--browser' in sys.argv:actual_browser()
