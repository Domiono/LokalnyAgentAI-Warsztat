"""Actual browser static disclosure oracle; zero network, no remote page claims."""
import json,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
import fixture074 as F
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True);context=browser.new_context();requests=[];context.route('**/*',lambda route:(requests.append(route.request.url),route.abort()));page=context.new_page();rows=[]
 for c in F.CASES:
  page.set_content(F.document(c).decode());render=page.locator('main').inner_text()
  assert c['good'] in render,c['id']
  if c['summary']:assert c['summary'] in render,c['id']
  if c['bad']:assert c['bad'] not in render,(c['id'],render)
  for key,sel in [('links','a[href]'),('tables','table')]:
   actual=page.locator('main '+sel).evaluate_all('(nodes)=>nodes.filter(e=>e.checkVisibility({checkVisibilityCSS:true,checkOpacity:true})).length');assert actual==c[key],(c['id'],key,actual)
  if c['id']=='openfalse':assert page.locator('details').evaluate('(el)=>el.open') is True
  if c['id']=='archive':
   disclosure=page.locator('details>summary');disclosure.click();assert page.locator('details').evaluate('(e)=>e.open') and c['bad'] in page.locator('main').inner_text();disclosure.click();assert not page.locator('details').evaluate('(e)=>e.open') and c['bad'] not in page.locator('main').inner_text()
  rows.append({'id':c['id'],'rendered':render,'link_count':c['links'],'table_count':c['tables']});page.screenshot(path=str(out/(c['id']+'.png')))
 assert not requests;data={'browser':browser.version,'rows':rows,'requests':requests,'explicit_open_close_verified':True};browser.close()
(out/'oracle.txt').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print('PASS actual Chromium static details visibility eight documents and explicit open/close; zero network.')
