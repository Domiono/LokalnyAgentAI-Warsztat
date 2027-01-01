"""Actual Chromium UI proposed gate; synthetic localhost only."""
import os
from playwright.sync_api import sync_playwright,expect
from test_review_typed071_http import Integration
import test_typed_research071 as benchmark

def main():
 f=Integration();f.setUp()
 try:
  with sync_playwright() as p:
   opts={'headless':True}
   if os.getenv('BOB071_CHROMIUM'):opts.update(executable_path=os.environ['BOB071_CHROMIUM'],args=['--no-sandbox','--disable-dev-shm-usage'])
   b=p.chromium.launch(**opts);page=b.new_page();errors=[];dialogs=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(dialogs.append(d.message),d.accept()));page.goto(f.url+'/#'+f.token)
   page.locator('#turn-ceiling071').select_option('local_only');page.locator('#browser066-toggle').click();page.locator('#browser071-review>summary').click();page.locator('#browser071-enable').click();expect(page.locator('#browser071-live')).to_be_visible();page.get_by_text('Sprawdź konkretne pola w publicznych źródłach',exact=True).click()
   c=benchmark.CASES[2];d=f.case(c)
   def fill(d):
    page.locator('#browser071-typed-question').fill(d['question'])
    for i,field in enumerate(d['fields'],1):page.locator(f'#browser071-typed-label{i}').fill(field['label']);page.locator(f'#browser071-typed-unit{i}').fill(field['unit'])
   fill(d);page.locator('#browser071-typed-search').click();expect(page.locator('#browser071-status')).to_contain_text('Tryb lokalny');assert not f.fixture.server.trace
   page.locator('#browser066-toggle').click();page.locator('#turn-ceiling071').select_option('legacy');page.locator('#browser066-toggle').click();page.locator('#browser071-typed-search').click();result=page.locator('#browser071-result');expect(result).to_contain_text('64 MiB');expect(result).to_contain_text('2.4.0');expect(result).to_contain_text('Nie potwierdzono aktualności ani pełnej odpowiedzi.');assert len(f.fixture.server.trace)==6 and '64 MiB' not in dialogs[-1]
   f.case(benchmark.CASES[6]);fill(f.case(benchmark.CASES[6]));page.locator('#browser071-typed-label2').fill('');page.locator('#browser071-typed-unit2').fill('');page.locator('#browser071-typed-search').click();expect(result).to_contain_text('brak odczytanego dowodu');expect(result).to_contain_text('Brakujące pola');assert '900 MiB' not in result.inner_text() and len(f.fixture.server.trace)==5 and not errors
   b.close();print('PASS actual Chromium same-owner typed scope, no public GET in local-only, bounded actual split values and unknown.')
 finally:f.tearDown()
if __name__=='__main__':main()
