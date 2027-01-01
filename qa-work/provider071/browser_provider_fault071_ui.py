"""Actual Chromium UI proposed gate: partial provider response held, no body/fallback.
Also reusable strict authenticated local HTTP fixture (no live destination)."""
import os,html,urllib.parse
from unittest.mock import patch
from test_review_typed071_http import Integration
import test_typed_research071 as benchmark,web_search
CASE=benchmark.CASES[0]
def truncated(self):
 host=self.headers.get('Host');self.server.trace.append((host,self.path));assert host==web_search.HOST,(host,self.path)
 query=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('q',[''])[0];assert query==self.server.expected_query
 raw=('<a class="result__a" href="https://r01-4.example.org/docs">Dokumentacja</a><a class="result__snippet" href="https://r01-4.example.org/docs">'+html.escape(CASE.question)+' 777 MiB fake snippet</a>').encode()
 self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(raw)+10));self.send_header('Connection','close');self.end_headers();self.wfile.write(raw);self.wfile.flush()
def actual_http():
 f=Integration();f.setUp()
 try:
  with patch.object(benchmark.Fixture,'do_GET',truncated):
   f.api('review_enable',confirmation=True);d=f.case(CASE);p=f.api('review_typed_prepare',**d);assert f.fixture.server.trace==[]
   f.api('review_typed_run',expected=400,token=p['token'],plan_sha=p['plan_sha'],confirmation=True,network_ceiling071='local_only');assert not f.fixture.server.trace
   r=f.api('review_typed_run',token=p['token'],plan_sha=p['plan_sha'],confirmation=True);b=r['result'];assert b['search_state']=='unavailable' and b['attempts']==[] and all(x['state']=='unknown' for x in b['criteria']) and not b['truth_verified'];assert len(f.fixture.server.trace)==1 and f.fixture.server.trace[0][0]==web_search.HOST
   assert f.api('review_status',network_ceiling071='local_only')['result']==b and len(f.fixture.server.trace)==1
   print('PASS authenticated HTTP actual incomplete provider frame, one GET, zero body/fallback, saved unknown locally')
 finally:f.tearDown()
def actual_browser():
 from playwright.sync_api import sync_playwright,expect
 f=Integration();f.setUp()
 try:
  with patch.object(benchmark.Fixture,'do_GET',truncated),sync_playwright() as p:
   opts={'headless':True}
   if os.getenv('BOB071_CHROMIUM'):opts.update(executable_path=os.environ['BOB071_CHROMIUM'],args=['--no-sandbox','--disable-dev-shm-usage'])
   b=p.chromium.launch(**opts);page=b.new_page();errors=[];dialogs=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(dialogs.append(d.message),d.accept()));page.goto(f.url+'/#'+f.token)
   page.locator('#browser066-toggle').click();page.locator('#browser071-review>summary').click();page.locator('#browser071-enable').click();expect(page.locator('#browser071-live')).to_be_visible();page.get_by_text('Sprawdź konkretne pola w publicznych źródłach',exact=True).click();d=f.case(CASE)
   page.locator('#browser071-typed-question').fill(d['question']);page.locator('#browser071-typed-label1').fill(d['fields'][0]['label']);page.locator('#browser071-typed-unit1').fill(d['fields'][0]['unit']);assert not f.fixture.server.trace
   page.locator('#browser071-typed-search').click();result=page.locator('#browser071-result');expect(result).to_contain_text('Wyszukiwarka niedostępna. Nie ponawiam.');expect(result).to_contain_text('brak odczytanego dowodu');expect(result).to_contain_text('Nie potwierdzono aktualności ani pełnej odpowiedzi.');assert '777 MiB' not in result.inner_text() and len(f.fixture.server.trace)==1 and f.fixture.server.trace[0][0]==web_search.HOST and not errors
   assert f.api('review_status',network_ceiling071='local_only')['result']['search_state']=='unavailable' and len(f.fixture.server.trace)==1;b.close();print('PASS actual Windows Chromium strict incomplete provider frame, one search, no body/fallback, unknown.')
 finally:f.tearDown()
if __name__=='__main__':
 import sys
 actual_http()
 if '--browser' in sys.argv:actual_browser()
