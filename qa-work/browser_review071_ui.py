"""Disposable real Chromium UI gate, synthetic public pages served only by localhost."""
import os,json
from playwright.sync_api import sync_playwright,expect
from test_browser_review071_http import Test,A,B,C,ROOT,pages

def main():
 f=Test();f.setUp()
 try:
  with sync_playwright() as p:
   opts={'headless':True}
   if os.getenv('BOB071_CHROMIUM'):opts.update(executable_path=os.environ['BOB071_CHROMIUM'],args=['--no-sandbox','--disable-dev-shm-usage'])
   browser=p.chromium.launch(**opts);page=browser.new_page();errors=[];dialogs=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(dialogs.append(d.message),d.accept()))
   page.goto(f.url+'/#'+f.token);page.locator('#browser066-toggle').click();expect(page.locator('#browser066-panel')).to_be_visible();page.locator('#browser071-review>summary').click();expect(page.locator('#browser071-enable')).to_be_visible();page.locator('#browser071-enable').click();expect(page.locator('#browser071-live')).to_be_visible();assert not f.fixture.trace
   def op(url):page.locator('#browser066-address').fill(url);page.locator('#browser066-open').click();expect(page.locator('#browser066-current')).to_have_text(url);expect(page.locator('#browser071-pin')).to_be_enabled()
   op(A);page.locator('#browser071-pin').click();expect(page.locator('#browser071-pins input')).to_have_count(1);assert A in dialogs[-1] and '5 kg' in dialogs[-1]
   page.locator('#browser071-root').fill(ROOT);page.locator('#browser071-links').click();expect(page.locator('#browser071-references button')).to_have_count(2);assert 'hidden reference' not in page.locator('#browser071-references').inner_text();assert len(f.fixture.trace)==1
   page.locator('#browser071-symbol').fill('DrawBand');page.locator('#browser071-linkphrase').fill('local contour');page.locator('#browser071-references button').nth(0).click();expect(page.locator('#browser071-result')).to_contain_text('local contour');expect(page.locator('#browser071-result')).to_contain_text('odczytany kontekst');assert 'bez internetu' in dialogs[-1] and len(f.fixture.trace)==1
   page.locator('#browser071-links').click();expect(page.locator('#browser071-references button')).to_have_count(2);page.locator('#browser071-symbol').fill('LayerDock');page.locator('#browser071-linkphrase').fill('Never observed.');page.locator('#browser071-references button').nth(1).click();expect(page.locator('#browser071-result')).to_contain_text('LayerDock handles a bounded buffer.');expect(page.locator('#browser071-result')).to_contain_text('brak odczytanego dowodu');assert B+'#LayerDock' in dialogs[-1];assert len(f.fixture.trace)==2
   op(C);page.locator('#browser071-pin').click();expect(page.locator('#browser071-pins input')).to_have_count(2);page.locator('#browser071-pins input').nth(0).check();page.locator('#browser071-pins input').nth(1).check();f.fixture.pages=pages(12,13)
   for name,value in [('question','Porównaj masę Noro.'),('phrase','Nieodczytane wymaganie'),('before','Masa Noro wynosi'),('unit','kg'),('after','w obudowie.')]:page.locator('#browser071-'+name).fill(value)
   page.locator('#browser071-compare').click();result=page.locator('#browser071-result');expect(result).to_contain_text('sprzeczne deklaracje');expect(result).to_contain_text('5 kg');expect(result).to_contain_text('7 kg');actual=f.api('review_status')['result'];assert actual['truth_verified'] is False and actual['network_attempted'] is False and len(f.fixture.trace)==3 and '90 kg' not in result.inner_text()
   page.locator('#browser071-disable').click();expect(page.locator('#browser071-live')).to_be_hidden();expect(page.locator('#browser066-current')).to_have_text(C);assert len(f.fixture.trace)==3 and not errors,errors
   browser.close();print('PASS actual Chromium browser review UI, explicit exact sections, local zero GET, selected cross-page one GET, signed historical 5/7 conflict, no hidden evidence, preserved legacy text.')
 finally:f.tearDown()
if __name__=='__main__':main()
