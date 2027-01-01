"""Actual authenticated GUI/Chromium paths; same real synthetic HTTP as Android."""
import os,sys,urllib.parse,json
from unittest.mock import patch
from test_review_typed071_http import Integration
import test_typed_research071 as benchmark,ui_fixture071 as F

def expected_trace(*urls):return [(F.DOMAIN,'/html/?'+urllib.parse.urlencode({'q':F.QUERY}))]+[(urllib.parse.urlsplit(u).hostname,urllib.parse.urlsplit(u).path) for u in urls]
def check_links(entry):
 assert [(x['url'],x['label'],x['snippet']) for x in entry['links']]==[(F.A,'Norvel Alpha',F.S1),(F.B,'Norvel Beta',F.S2)],entry['links']
 assert all(x not in entry['text'] for x in ('FAKE','DECOY','norvel-decoy')) and F.S1 in entry['text'] and F.S2 in entry['text']
def check_capture(body):
 assert body['search_state']=='received' and body['criteria'][0]['state']=='conflicting_declarations' and [e['value'] for e in body['criteria'][0]['evidence']]==['64 MiB','96 MiB'] and [e['url'] for e in body['criteria'][0]['evidence']]==[F.A,F.B] and not body['truth_verified']
 assert len(body['attempts'])==2

def actual_http():
 f=Integration();f.setUp()
 try:
  with patch.object(benchmark.Fixture,'do_GET',F.dispatch):
   t=f.fixture.server.trace;request={'scope':'web','query':F.QUERY}
   f.api('search',expected=400,network_ceiling071='local_only',**request);assert not t
   r=f.api('search',**request);entry=r['entry'];check_links(entry);assert t==expected_trace();x=f.api('link',index=1,id=entry['id']);assert x['entry']['address']==F.A and t==expected_trace(F.A);assert f.api('back',id=x['entry']['id'])['entry']==entry and t==expected_trace(F.A)
   f.api('review_enable',confirmation=True);d={'question':F.QUESTION,'fields':[{'label':F.LABEL,'unit':'MiB'}]};p=f.api('review_typed_prepare',**d);assert t==expected_trace(F.A);f.api('review_typed_run',expected=400,token=p['token'],plan_sha=p['plan_sha'],confirmation=True,network_ceiling071='local_only');assert t==expected_trace(F.A);result=f.api('review_typed_run',token=p['token'],plan_sha=p['plan_sha'],confirmation=True)['result'];check_capture(result);assert t==expected_trace(F.A)+expected_trace(F.A,F.B);assert f.api('review_status',network_ceiling071='local_only')['result']==result and t==expected_trace(F.A)+expected_trace(F.A,F.B)
   print('AUTH_HTTP_TRACE='+json.dumps(t,ensure_ascii=False));print('AUTH_HTTP_LINKS='+json.dumps(entry['links'],ensure_ascii=False));print('PASS authenticated local HTTP discovery with exact snippets, explicit selected URL, cached history and source-bound typed conflict, no decoys.')
 finally:f.tearDown()

def actual_browser():
 from playwright.sync_api import sync_playwright,expect
 f=Integration();f.setUp()
 try:
  with patch.object(benchmark.Fixture,'do_GET',F.dispatch),sync_playwright() as p:
   opts={'headless':True}
   if os.getenv('BOB071_CHROMIUM'):opts.update(executable_path=os.environ['BOB071_CHROMIUM'],args=['--no-sandbox','--disable-dev-shm-usage'])
   b=p.chromium.launch(**opts);page=b.new_page();errors=[];dialogs=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:(dialogs.append(d.message),d.accept()));page.goto(f.url+'/#'+f.token)
   def ready():expect(page.locator('#browser066-status')).to_contain_text('Odczyt gotowy.')
   page.locator('#turn-ceiling071').select_option('local_only');page.locator('#browser066-toggle').click();expect(page.locator('#browser066-panel')).to_be_visible();expect(page.locator('#browser066-status')).not_to_contain_text('Pracuję…');page.locator('#browser066-address').fill(F.QUERY);page.locator('#browser066-search').click();expect(page.locator('#browser066-status')).to_contain_text('Tryb lokalny');assert not f.fixture.server.trace
   page.locator('#browser066-toggle').click();page.locator('#turn-ceiling071').select_option('legacy');page.locator('#browser066-toggle').click();expect(page.locator('#browser066-panel')).to_be_visible();expect(page.locator('#browser066-status')).not_to_contain_text('Pracuję…');page.locator('#browser066-address').fill(F.QUERY);page.locator('#browser066-search').click();ready();results=page.locator('#browser066-text');expect(results).to_contain_text(F.S1);expect(results).to_contain_text(F.S2);expect(page.locator('#browser066-links button')).to_have_text(['Norvel Alpha · '+F.A,'Norvel Beta · '+F.B]);assert 'FAKE' not in results.inner_text() and 'DECOY' not in results.inner_text();assert f.fixture.server.trace==expected_trace()
   page.locator('#browser066-links button').nth(0).click();expect(page.locator('#browser066-current')).to_have_text(F.A);ready();expect(page.locator('#browser066-text')).to_contain_text('Pierwszy dokument techniczny zawiera jawne dane testowe o buforze.');assert f.fixture.server.trace==expected_trace(F.A);page.locator('#browser066-back').click();expect(page.locator('#browser066-current')).to_have_text(F.QUERY);expect(page.locator('#browser066-status')).to_contain_text('bez ponownego połączenia');expect(results).to_contain_text(F.S1);assert f.fixture.server.trace==expected_trace(F.A)
   page.locator('#browser071-review>summary').click();expect(page.locator('#browser071-status')).to_have_text('Gotowe.');page.locator('#browser071-enable').click();expect(page.locator('#browser071-live')).to_be_visible();page.get_by_text('Sprawdź konkretne pola w publicznych źródłach',exact=True).click();page.locator('#browser071-typed-question').fill(F.QUESTION);page.locator('#browser071-typed-label1').fill(F.LABEL);page.locator('#browser071-typed-unit1').fill('MiB');assert f.fixture.server.trace==expected_trace(F.A);page.locator('#browser071-typed-search').click();result=page.locator('#browser071-result');expect(result).to_contain_text('sprzeczne deklaracje');expect(result).to_contain_text(F.ROW_A);expect(result).to_contain_text(F.ROW_B);expect(result).to_contain_text('Nie potwierdzono aktualności ani pełnej odpowiedzi.');assert 'DECOY' not in result.inner_text() and 'FAKE' not in result.inner_text() and not errors,errors;assert f.fixture.server.trace==expected_trace(F.A)+expected_trace(F.A,F.B);check_capture(f.api('review_status',network_ceiling071='local_only')['result']);assert f.fixture.server.trace==expected_trace(F.A)+expected_trace(F.A,F.B);print('ACTUAL_BROWSER_TRACE='+json.dumps(f.fixture.server.trace,ensure_ascii=False));b.close();print('PASS actual Windows Chromium discovery exact visible results/snippets, selected source and cached history, approved typed conflict, no hidden/ad/duplicate requests, local-only zero.')
 finally:f.tearDown()
if __name__=='__main__':
 actual_http()
 if '--browser' in sys.argv:actual_browser()
