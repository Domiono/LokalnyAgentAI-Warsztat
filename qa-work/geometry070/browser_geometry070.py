"""Actual Windows native pinned Node + Chromium local CSG UI gate."""
import json,os,sys,subprocess,tempfile,sqlite3,shutil
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from test_gui_browser070 import api,stop
from geometry_ui_cases070 import CASES
from geometry_ui_verify070 import verify
from node_windows_pin070 import provision_local,verify_files,EXE_SHA
from geometry_package070 import verify_geometry_package,DEPS
import launch,gui
assert sys.platform=='win32'
CHILD=r"""
import sys
from pathlib import Path
from gui import serve
from managed_engine import ManagedEngine
from launch import managed_gui_state
# Real idle ManagedEngine with no weights installed; no text task allowed.
# Same production launch helper as launch.py main, with denied model spawn.
def no_spawn(*a,**k):raise AssertionError("text inference forbidden")
node=Path(sys.argv[3]);marker=Path(sys.argv[2]).parent/'no-model-installed.txt';marker.write_text("synthetic QA; not model weights")
model=ManagedEngine(node,marker,spawn=no_spawn,logdir=marker.parent)
assert model.proc is None and model.active is None
s=managed_gui_state(model,Path(sys.argv[1]),sys.argv[2],False)
serve(s,no_browser=True)
"""
def start(root,db,runtime,photo_only=False):
 if photo_only:
  # Exact CLI used by bootstrap.py choice 4: no model download/engine.
  args=[sys.executable,'-u',str(Path(gui.__file__).resolve()),'--project',str(root),'--memory',str(db),'--port','18080','--photo-only','--no-browser']
 else:args=[sys.executable,'-u','-c',CHILD,str(root),str(db),str(runtime/'node.exe')]
 p=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 url=p.stdout.readline().decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:')
 return p,url
def history(db):
 with closing(sqlite3.connect(db)) as c:return c.execute('SELECT id,role,content FROM chat_messages ORDER BY id').fetchall()
def fill(page,case):
 f=CASES[case];page.locator('#geometry070-add').click();rows=page.locator('#geometry070-parts fieldset');assert rows.count()==2
 for i,r in enumerate(f['parts']):
  row=rows.nth(i);row.get_by_label('Kształt',exact=True).select_option(r['form'])
  if i:row.get_by_label('Działanie',exact=True).select_option(r['op'])
  for axis,n in zip('ABC',r['dimensions_cm']):
   e=row.get_by_label('Wymiar '+axis+' (cm)',exact=True)
   if e.is_enabled():e.fill(str(n))
  for axis,n in zip('XYZ',r['center_cm']):row.get_by_label('Środek '+axis+' (cm)',exact=True).fill(str(n))
 for label,values in [('Najniższy punkt',f['min_cm']),('Najwyższy punkt',f['max_cm'])]:
  for axis,n in zip('XYZ',values):page.get_by_label(label+' '+axis+' (cm)',exact=True).fill(str(n))
 page.get_by_label('Liczba otworów przelotowych',exact=True).fill(str(f['holes']))
 page.get_by_label('Co ma być pod punktem?',exact=True).select_option('clear' if f['checks'][0]['clear'] else 'hit')
 if not f['checks'][0]['clear']:page.get_by_label('Oczekiwana odległość (cm)',exact=True).fill(str(f['checks'][0]['distance_cm']))
def open_page(browser,url):
 page=browser.new_page(accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.goto(url)
 expect(page.locator('#geometry070-enable')).to_be_disabled()
 page.locator('#geometry070-panel summary').click();expect(page.locator('#geometry070-enable')).to_be_enabled()
 assert api(url,'pilot070_geometry_status',{})==(200,{'available':True,'enabled':False})
 expect(page.locator('#geometry070-controls')).to_be_hidden()
 page.locator('#geometry070-enable').click();expect(page.locator('#geometry070-controls')).to_be_visible()
 return page,errors
def call(url,name,d,code=200):
 status,r=api(url,'pilot070_geometry_'+name,d);assert status==code,(status,r);return r
def prepare(page):
 with page.expect_response(lambda r:r.url.endswith('/api/pilot070_geometry_prepare') and r.request.method=='POST') as ans:
  page.locator('#geometry070-prepare').click()
 assert ans.value.status==200;d=ans.value.json()
 expect(page.locator('#geometry070-select')).to_be_visible();expect(page.locator('#geometry070-preview')).to_be_hidden();assert d['saved'] is False
 return d
def compute(page):
 with page.expect_response(lambda r:r.url.endswith('/api/pilot070_geometry_select') and r.request.method=='POST',timeout=30000) as ans:
  page.locator('#geometry070-select').click()
 assert ans.value.status==200;d=ans.value.json();expect(page.locator('#geometry070-preview')).to_be_visible();expect(page.locator('#geometry070-save')).to_be_visible()
 assert page.locator('#geometry070-preview').evaluate('(x)=>x.complete && x.naturalWidth===256 && x.naturalHeight===256')
 return d
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 p=Path(td);root=p/'project';root.mkdir();original=b'synthetic untouched';(root/'original.txt').write_bytes(original)
 db=p/'chat.sqlite';script=Path(sys.argv[2]).resolve(strict=True)
 # Stage only the exact licensed dependencies into the disposable packaged
 # app layout. Both real launch paths resolve this fixed module directory.
 app=Path(launch.__file__).absolute().parent;assert Path(gui.__file__).absolute().parent==app
 geometry=app/'geometry';target=geometry/'geometry.mjs';assert target.read_bytes()==script.read_bytes()
 package=geometry/'package';runtime=geometry/'node-runtime'
 assert not package.exists() and not runtime.exists()
 verify_geometry_package(script);package.mkdir()
 for name in DEPS:shutil.copyfile(script.parent/'package'/name,package/name)
 verify_geometry_package(target)
 node=provision_local(Path(sys.argv[1]),runtime);assert verify_files(runtime)==node
 assert set(x.name for x in runtime.iterdir())=={'node.exe','LICENSE'}
 print('PASS exact official standalone archive and fixed app package bytes',EXE_SHA,flush=True)
 browser=pw.chromium.launch(headless=True);proc,url=start(root,db,runtime,photo_only=True)
 try:
  assert api(url,'pilot070_geometry_status',{},False)[0]==403
  page,errors=open_page(browser,url);before=history(db)
  fill(page,'bored-box');old=prepare(page);page.locator('#geometry070-discard').click();expect(page.locator('#geometry070-select')).to_be_hidden()
  draft=prepare(page);call(url,'select',{'token':old['token'],'confirmation':True},400)
  page.get_by_label('Czerwony (0–100%)',exact=True).fill('38');expect(page.locator('#geometry070-select')).to_be_hidden()
  page.get_by_label('Czerwony (0–100%)',exact=True).fill('37');edited=prepare(page)
  call(url,'select',{'token':draft['token'],'confirmation':True},400);draft=edited
  r=compute(page);assert history(db)==before
  with page.expect_download() as download:page.locator('#geometry070-save').click()
  raw=Path(download.value.path()).read_bytes();print(json.dumps(verify(raw,'bored-box','python')),flush=True)
  call(url,'export',{'token':r['token'],'sha':r['sha'],'confirmation':True},400)
  page.locator('#geometry070-disable').click();expect(page.locator('#geometry070-controls')).to_be_hidden()
  assert not errors,errors;page.close();stop(proc);proc,url=start(root,db,runtime)
  assert history(db)==before
  page,errors=open_page(browser,url);fill(page,'offset-ball');draft2=prepare(page)
  call(url,'select',{'token':draft['token'],'confirmation':True},400)
  r2=compute(page);call(url,'export',{'token':r['token'],'sha':r['sha'],'confirmation':True},400)
  with page.expect_download() as download:page.locator('#geometry070-save').click()
  raw2=Path(download.value.path()).read_bytes();print(json.dumps(verify(raw2,'offset-ball','python')),flush=True)
  assert history(db)==before and not errors and {x.name:x.read_bytes() for x in root.iterdir()}=={'original.txt':original}
  dep=package/'package.json';raw_dep=dep.read_bytes()
  try:
   dep.write_bytes(raw_dep+b'\n')
   assert api(url,'pilot070_geometry_status',{})==(200,{'available':False,'enabled':False})
   call(url,'enable',{'confirmation':True},400)
  finally:dep.write_bytes(raw_dep)
  assert api(url,'pilot070_geometry_status',{})==(200,{'available':True,'enabled':False})
  print('PASS GEOMETRY070 WINDOWS actual reviewed novel CSG, real photo-only CLI and managed launcher helper, preview, discard, duplicate/stale export, process restart, feature-off and package tamper hold, source unchanged',flush=True)
 finally:stop(proc);browser.close()
