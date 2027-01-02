"""Actual Windows Chromium via authenticated local Bob app, exact four synthetic HTTP GET."""
import os,json
from contextlib import ExitStack
from unittest.mock import patch
from test_browser_review071_http import Test,Fixture
import pin_fixture072 as F
import memory_browser_bridge072 as M
def trace(f):return [list(x) for x in f.fixture.trace]
def main():
 from playwright.sync_api import sync_playwright,expect
 f=Test();f.setUp()
 try:
  with patch.object(Fixture,'do_GET',F.dispatch),sync_playwright() as pw,ExitStack() as stack:
   opts={'headless':True}
   if os.getenv('BOB071_CHROMIUM'):opts.update(executable_path=os.environ['BOB071_CHROMIUM'],args=['--no-sandbox','--disable-dev-shm-usage'])
   b=pw.chromium.launch(**opts);page=b.new_page();errors=[];dialogs=[];approve=[True];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(dialogs.append(d.message),d.accept() if approve[0] else d.dismiss()));page.goto(f.url+'/#'+f.token)
   seen=M.observe(f);stack.enter_context(M.observe_stream(f,seen))
   def send_local(item):
    q,e,n,fact=item;before=len(seen);bubble=page.locator('#chat-history .bubble');count=bubble.count()
    page.locator('#turn-ceiling071').select_option('local_only');page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(bubble).to_have_count(min(40,count+2));expect(bubble.nth(-2)).to_have_text(q);expect(bubble.last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled();assert len(seen)==before+1;M.verify(seen[-1],item)
   expect(page.locator('#chat-history .bubble')).to_have_count(0)
   for item in M.INITIAL:send_local(item)
   assert trace(f)==[]
   # Public browser must start only after explicit standard scope selection.
   page.locator('#turn-ceiling071').select_option('legacy')
   page.locator('#browser066-toggle').click();expect(page.locator('#browser066-status')).not_to_contain_text('Pracuję…');page.locator('#browser071-review>summary').click();expect(page.locator('#browser071-status')).to_have_text('Gotowe.');page.locator('#browser071-enable').click();expect(page.locator('#browser071-live')).to_be_visible()
   clock=[1000];f.server.state.browser066.now=lambda:clock[0]
   rows=page.locator('#browser071-pins > div');pin=page.locator('#browser071-pin')
   def find(url):return rows.filter(has_text=url)
   def add(url,n,at,t):
    clock[0]=at;page.locator('#browser066-address').fill(url);page.locator('#browser066-open').click();expect(page.locator('#browser066-text')).to_contain_text(F.row(n));assert trace(f)==F.EXPECTED[:t]
    expect(pin).to_be_enabled();pin.click();expect(rows).to_have_count(t);assert trace(f)==F.EXPECTED[:t]
   add(F.A,25,1000,1);add(F.B,12,301000,2);add(F.C,50,301001,3)
   prior=f.api('review_status');old,valid,other=prior['pins']
   clock[0]=602000;page.locator('#browser066-address').fill(F.A);page.locator('#browser066-open').click();expect(page.locator('#browser066-text')).to_contain_text(F.row(40));assert trace(f)==F.EXPECTED
   scope=page.locator('#browser072-ceiling');scope.click();expect(scope).to_have_attribute('aria-pressed','true');expect(scope).to_be_enabled();expect(pin).to_be_disabled()
   expect(rows).to_have_count(3);expect(find(F.A)).to_contain_text('odczyt wygasł');expect(find(F.A).locator('input')).to_be_disabled();expect(find(F.B).locator('input')).to_be_enabled();expect(find(F.C).locator('input')).to_be_enabled()
   remove=find(F.A).get_by_role('button',name='Odepnij odczyt',exact=True);approve[0]=False
   with page.expect_event('dialog',predicate=lambda d:'Odpiąć tylko ten odczyt?' in d.message):remove.click()
   expect(page.locator('#browser071-status')).to_have_text('Gotowe.');expect(rows).to_have_count(3);assert F.A in dialogs[-1] and trace(f)==F.EXPECTED and f.api('review_status')['pins']==prior['pins']
   approve[0]=True
   with page.expect_event('dialog',predicate=lambda d:'Odpiąć tylko ten odczyt?' in d.message):remove.click()
   expect(rows).to_have_count(2);expect(find(F.A)).to_have_count(0);expect(find(F.B).locator('input')).to_be_enabled();expect(find(F.C).locator('input')).to_be_enabled();expect(pin).to_be_enabled()
   after=f.api('review_status');assert after['session']==prior['session'] and after['pins']==[valid,other] and after['pin_status072']=={valid['receipt_id']:True,other['receipt_id']:True} and trace(f)==F.EXPECTED
   def compare(urls,values):
    for el in rows.locator('input').all():
     if el.is_checked():el.uncheck()
    for url in urls:find(url).locator('input').check()
    for field,v in [('question',F.QUESTION),('before',F.BEFORE),('unit',F.UNIT),('after',F.AFTER)]:page.locator('#browser071-'+field).fill(v)
    page.locator('#browser071-compare').click();result=page.locator('#browser071-result')
    for n in values:expect(result).to_contain_text(F.row(n))
    expect(result).to_contain_text('sprzeczne deklaracje');assert F.row(25) not in result.inner_text() and F.row(90) not in result.inner_text()
    body=f.api('review_status',network_ceiling071='local_only')['result'];assert body['network_attempted'] is False and body['truth_verified'] is False and {e['context'] for e in body['criteria'][0]['evidence']}=={F.row(n) for n in values} and trace(f)==F.EXPECTED
   compare([F.B,F.C],[12,50]);pin.click();expect(rows).to_have_count(3);expect(find(F.A).locator('input')).to_be_enabled();current=f.api('review_status')
   assert current['pins'][:2]==[valid,other] and current['pins'][2]['url']==F.A and current['pins'][2]['receipt_id']!=old['receipt_id'] and current['pins'][2]['captured_ms']>old['captured_ms'] and all(current['pin_status072'].values())
   compare([F.A,F.C],[40,50]);page.locator('#browser066-open').click();expect(page.locator('#browser066-status')).to_contain_text('Tryb lokalny');assert trace(f)==F.EXPECTED and not errors,errors
   prior_session=current['session'];prior_receipt=current['pins'][2]['receipt_id'];n=len(seen);bubble=page.locator('#chat-history .bubble');count=bubble.count()
   page.locator('#browser066-share').click();expect(page.locator('#chat-page')).to_be_visible();expect(bubble).to_have_count(min(40,count+2));expect(bubble.nth(-2)).to_have_text('Przenieś do rozmowy odczyt: '+F.A);expect(bubble.last).to_contain_text(F.row(40));assert len(seen)==n+1;M.verify_share(seen[-1],F.A,F.row(40))
   assert not f.api('review_status')['enabled'] and trace(f)==F.EXPECTED
   f.api('review_remove_pin072',session=prior_session,receipt_id=prior_receipt,confirmation=True,expected=400,network_ceiling071='local_only')
   for item in M.AFTER_SHARE:send_local(item)
   assert trace(f)==F.EXPECTED
   page.locator('#browser066-toggle').click();expect(page.locator('#browser066-status')).not_to_contain_text('Pracuję…')
   if page.locator('#browser071-review').get_attribute('open') is None:page.locator('#browser071-review>summary').click()
   expect(page.locator('#browser071-status')).to_have_text('Gotowe.');page.locator('#browser071-enable').click();expect(page.locator('#browser071-live')).to_be_visible();expect(rows).to_have_count(0);expect(pin).to_be_disabled()
   s=f.api('review_status');assert s['session']!=prior_session and s['pins']==[] and not s['can_pin'] and trace(f)==F.EXPECTED and not errors
   print('PASS actual Windows Chromium composed local memory/browser owner, cached public share cannot authorize private correction, fresh provenance/correction verified, prior review and pin authority held, exact four GET.',flush=True)
   b.close();print('ACTUAL_BROWSER_TRACE='+json.dumps(trace(f)));print('PASS actual Windows Chromium expired pin nonselectable, canceled no mutation, confirmed exact removal, other signed pins retained, repin fresh already-read source and compare locally, exact four GET.')
 finally:f.tearDown()
if __name__=='__main__':main()
