"""Inert actual Windows Chromium gate. Prior pinned launcher/package route only."""
import os,sys,json,subprocess,tempfile,shutil,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from browser_compound072 import SOURCE,fill_part,fill_contact,compound_fields,resp
from node_windows_pin070 import provision_local,verify_files
from geometry_package070 import verify_geometry_package,DEPS
import gui,launch
assert sys.platform=="win32"
app=Path(launch.__file__).absolute().parent;assert Path(gui.__file__).absolute().parent==app
script=Path(sys.argv[2]).resolve(strict=True);target=app/'geometry/geometry.mjs';assert target.read_bytes()==script.read_bytes()
package=app/'geometry/package';runtime=app/'geometry/node-runtime';assert not package.exists() and not runtime.exists()
verify_geometry_package(script);package.mkdir()
for name in DEPS:shutil.copyfile(script.parent/'package'/name,package/name)
verify_geometry_package(target);node=provision_local(Path(sys.argv[1]),runtime);assert verify_files(runtime)==node
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 root=Path(td)/'project';root.mkdir();(root/'keep.txt').write_bytes(b'preserved')
 proc=subprocess.Popen([sys.executable,'-u',str(Path(gui.__file__).resolve()),'--project',str(root),'--memory',str(Path(td)/'db.sqlite'),'--port','18080','--photo-only','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ)
 browser=None
 try:
  url=proc.stdout.readline().decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:')
  browser=pw.chromium.launch(headless=True);p=browser.new_page(accept_downloads=True);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept());p.goto(url)
  p.locator('#geometry070-panel > summary').click();expect(p.locator('#geometry070-enable')).to_be_enabled();expect(p.locator('#geometry070-controls')).to_be_hidden()
  p.locator('#geometry070-enable').click();expect(p.locator('#geometry070-controls')).to_be_visible();p.locator('#geometry070-assembly > summary').click()
  for q in SOURCE['assembly']:fill_part(p,q)
  for i,e in enumerate(SOURCE['contacts']):
   p.locator('#geometry070-contact-add').click();fill_contact(p.locator('#geometry070-contact-list fieldset').nth(i),e)
  resp(p,'pilot070_geometry_prepare',lambda:p.locator('#geometry070-assembly-prepare').click())
  original=resp(p,'pilot070_geometry_select',lambda:p.locator('#geometry070-select').click());assert original['assembly'] and len(original['assembly_parts'])==3
  expect(p.locator('#geometry070-preview')).to_be_visible();old_preview=p.locator('#geometry070-preview').get_attribute('src');p.locator('#geometry070-revision > summary').click()
  compound_fields(p,bad=True);d=resp(p,'pilot072_geometry_compound_prepare',lambda:p.locator('#geometry070-compound-prepare').click());assert d['material_names']==['left'] and d['new_parts']==['right'] and d['replaced_parts']==['central']
  resp(p,'pilot072_geometry_compound_select',lambda:p.locator('#geometry070-compound-select').click(),400);expect(p.locator('#geometry070-compound')).to_be_hidden();assert p.locator('#geometry070-preview').get_attribute('src')==old_preview
  compound_fields(p);resp(p,'pilot072_geometry_compound_prepare',lambda:p.locator('#geometry070-compound-prepare').click());candidate=resp(p,'pilot072_geometry_compound_select',lambda:p.locator('#geometry070-compound-select').click());expect(p.locator('#geometry070-save')).to_be_hidden();assert p.locator('#geometry070-preview').get_attribute('src')==old_preview
  resp(p,'pilot072_geometry_compound_discard',lambda:p.locator('#geometry070-compound-discard').click());assert p.locator('#geometry070-preview').get_attribute('src')==old_preview
  compound_fields(p);resp(p,'pilot072_geometry_compound_prepare',lambda:p.locator('#geometry070-compound-prepare').click());r=resp(p,'pilot072_geometry_compound_select',lambda:p.locator('#geometry070-compound-select').click());assert r['sha']==candidate['sha']
  kept=resp(p,'pilot072_geometry_compound_keep',lambda:p.locator('#geometry070-compound-keep').click());assert kept['sha']==r['sha'] and [x['name'] for x in kept['assembly_parts']]==['deck','central','left','right']
  with p.expect_download() as downloaded:p.locator('#geometry070-save').click()
  raw=Path(downloaded.value.path()).read_bytes();assert hashlib.sha256(raw).hexdigest()==kept['sha']=='0f982384fbecc4550e2bf5ca9ddbb3eefa4a2dab6a1e1be94a58284a9db2179b'
  from scene_render066 import scene
  tri,metrics,_=scene(raw);assert len(raw)==3860 and len(tri)==48 and all(abs(x-y)<2e-6 for x,y in zip(metrics['lo']+metrics['hi'],[-.3,0,-.2,.3,.12,.2]))
  p.locator('#geometry070-disable').click();expect(p.locator('#geometry070-controls')).to_be_hidden()
  assert not errors,errors;assert list(root.iterdir())==[root/'keep.txt'] and (root/'keep.txt').read_bytes()==b'preserved'
  print('PASS COMPOUND072 WINDOWS actual production launcher and Chromium, rollback and explicit keep, exact GLB SHA',kept['sha'],'project untouched',flush=True)
 finally:
  if browser:browser.close()
  proc.terminate();proc.communicate(timeout=10)
