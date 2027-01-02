"""Actual Chromium visibility oracle for frozen synthetic HTML, no network/JS fetch."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
import fixture073 as F
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True)
 context=browser.new_context()
 requests=[]
 context.route('**/*',lambda route:(requests.append(route.request.url),route.abort()))
 page=context.new_page()
 for c in F.CASES:
  page.set_content(F.document(c).decode())
  hit=page.get_by_text(c['good'],exact=True)
  assert hit.count()==1 and hit.is_visible(),c['id']
  if c['bad']:
   bad=page.locator('p').filter(has_text=c['bad'])
   assert bad.count()>=1 and all(not bad.nth(i).is_visible() for i in range(bad.count())),c['id']
  if c['id']=='openflag':assert page.locator('dialog').evaluate('(el)=>el.open') is True
  if c['id']=='certificate':assert not page.locator('table').is_visible() and not page.locator('a').is_visible()
  if c['id']=='ordinary':assert page.locator('table').is_visible() and page.locator('a').is_visible()
  print('PASS actual Chromium default static visibility '+c['id'],flush=True)
 assert not requests,requests
 browser.close()
print('PASS Chromium actual frozen static visibility, no network; not Bob UI or physical device.')
