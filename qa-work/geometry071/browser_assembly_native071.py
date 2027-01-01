"""Actual Chromium visual form, exact local State/HTTP and downloaded GLB bytes."""
import json,os,sys,subprocess,tempfile,shutil,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from test_state071 import A
D=Path(__file__).parent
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
def fill(p,q):
 f=q['form'];p.locator('#geometry070-component-name').fill(q['name'])
 for lab,values in [('Położenie części',q['origin_cm']),('Punkt obrotu części',q['pivot_cm'])]:
  for axis,v in zip('XYZ',values):p.get_by_label(lab+' '+axis+' (cm)',exact=True).fill(str(v))
 for id,items in [('parts',f['parts']),('checks',f['checks'])]:
  rows=p.locator('#geometry070-'+id+' fieldset');n=rows.count()
  for _ in range(n,len(items)):p.locator('#geometry070-'+('add' if id=='parts' else 'add-check')).click()
  for _ in range(len(items),n):p.locator('#geometry070-'+('remove' if id=='parts' else 'remove-check')).click()
 for i,r in enumerate(f['parts']):
  row=p.locator('#geometry070-parts fieldset').nth(i);row.get_by_label('Kształt',exact=True).select_option(r['form'])
  if i:row.get_by_label('Działanie',exact=True).select_option(r['op'])
  for axis,v in zip('ABC',r['dimensions_cm']):row.get_by_label('Wymiar '+axis+' (cm)',exact=True).fill(str(v))
  for axis,v in zip('XYZ',r['center_cm']):row.get_by_label('Środek '+axis+' (cm)',exact=True).fill(str(v))
 for lab,v in zip(['Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'],f['material']):p.get_by_label(lab+' (0–100%)',exact=True).fill(str(v))
 for lab,values in [('Najniższy punkt',f['min_cm']),('Najwyższy punkt',f['max_cm'])]:
  for axis,v in zip('XYZ',values):p.get_by_label(lab+' '+axis+' (cm)',exact=True).fill(str(v))
 p.get_by_label('Liczba otworów przelotowych',exact=True).fill(str(f['holes']))
 for i,r in enumerate(f['checks']):
  row=p.locator('#geometry070-checks fieldset').nth(i)
  for axis,v in zip('XYZ',r['origin_cm']):row.get_by_label('Początek '+axis+' (cm)',exact=True).fill(str(v))
  row.get_by_label('Co ma być pod punktem?',exact=True).select_option('clear' if r['clear'] else 'hit')
  if not r['clear']:row.get_by_label('Oczekiwana odległość (cm)',exact=True).fill(str(r['distance_cm']))
 p.locator('#geometry070-assembly-add').click()
def resp(p,action,click):
 with p.expect_response(lambda r:r.url.endswith('/api/pilot070_geometry_'+action),timeout=30000) as ans:click()
 assert ans.value.status==200,ans.value.text();return ans.value.json()
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 root=Path(td)/'project';root.mkdir();(root/'keep.txt').write_bytes(b'preserved')
 proc=subprocess.Popen([sys.executable,'-u',str(Path(gui.__file__).resolve()),'--project',str(root),'--memory',str(Path(td)/'db.sqlite'),'--port','18080','--photo-only','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ)
 browser=None
 try:
  url=proc.stdout.readline().decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:')
  options={'headless':True};
  
  browser=pw.chromium.launch(**options);p=browser.new_page(accept_downloads=True);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept());p.goto(url)
  p.locator('#geometry070-panel > summary').click();expect(p.locator('#geometry070-enable')).to_be_enabled();expect(p.locator('#geometry070-controls')).to_be_hidden()
  p.locator('#geometry070-enable').click();expect(p.locator('#geometry070-controls')).to_be_visible()
  p.locator('#geometry070-assembly summary').click()
  f=A
  for q in f['assembly']:fill(p,q)
  assert p.locator('#geometry070-assembly-list li').count()==3
  for i,e in enumerate(f['contacts']):
   p.locator('#geometry070-contact-add').click();row=p.locator('#geometry070-contact-list fieldset').nth(i);row.get_by_label('Dolna część').select_option(e['lower']);row.get_by_label('Górna część').select_option(e['upper'])
   for j,point in enumerate(e['samples_cm']):
    for axis,v in zip('XYZ',point):row.get_by_label(f'Punkt {j+1} {axis} (cm)',exact=True).fill(str(v))
  d=resp(p,'prepare',lambda:p.locator('#geometry070-assembly-prepare').click());expect(p.locator('#geometry070-select')).to_be_visible()
  assert 'holder_b' in d['summary'] and 'punkt obrotu' in d['summary']
  r=resp(p,'select',lambda:p.locator('#geometry070-select').click());assert r['assembly'] and len(r['assembly_parts'])==3;expect(p.locator('#geometry070-preview')).to_be_visible()
  assert r['sha']=='bb44d0acdb2cf0ca0cc8d7136f91b47f7ac98743cc544f48898ce0ea04905399'
  p.locator('#geometry070-revision summary').click();p.get_by_label('Część do zmiany').select_option('holder_b')
  for lab,v in zip(['Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'],[90,40,20,0,50]):p.get_by_label('Nowy '+lab+' (0–100%)',exact=True).fill(str(v))
  for axis,v in zip('XYZ',[1,1,0]):p.get_by_label('Nowy punkt obrotu '+axis+' (cm)',exact=True).fill(str(v))
  d=resp(p,'revise',lambda:p.locator('#geometry070-revision-prepare').click());expect(p.locator('#geometry070-select')).to_be_visible()
  rr=resp(p,'select',lambda:p.locator('#geometry070-select').click());assert rr['sha']=='e0df1ab33fb4e72711532ad9f6331f1295e10ad089aada6871c7241e7261e9e0'
  with p.expect_download() as downloaded:p.locator('#geometry070-save').click()
  raw=Path(downloaded.value.path()).read_bytes();assert hashlib.sha256(raw).hexdigest()==rr['sha']
  from scene_render066 import scene
  import struct
  tri,metrics,_=scene(raw);assert len(tri)==1036 and all(abs(x-y)<2e-6 for x,y in zip(metrics['lo']+metrics['hi'],[-.25,0,-.14,.25,.19,.14]))
  doc=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);assert [q['name'] for q in doc['nodes']]==['panel','holder_a','holder_b']
  assert all(abs(x-y)<2e-6 for x,y in zip(doc['nodes'][2]['translation'],[.14,.12,-.01]))
  mat=doc['materials'][2]['pbrMetallicRoughness'];assert all(abs(x-y)<2e-6 for x,y in zip(mat['baseColorFactor'][:3],[.9,.4,.2]))
  print('Independent downloaded assembly proof',json.dumps({'sha256':rr['sha'],'bytes':len(raw),'triangles':len(tri),'bounds':metrics['lo']+metrics['hi'],'holder_b_pivot':doc['nodes'][2]['translation'],'holder_b_material':mat},sort_keys=True),flush=True)
  p.locator('#geometry070-disable').click();expect(p.locator('#geometry070-controls')).to_be_hidden()
  assert not errors,errors;assert list(root.iterdir())==[root/'keep.txt'] and (root/'keep.txt').read_bytes()==b'preserved'
  print('PASS ASSEMBLY071 WINDOWS actual production launcher and Chromium multi-part visual input and revision, exact State GLB export',rr['sha'],'default off, no JS exception, project unchanged')
 finally:
  if browser:browser.close()
  proc.terminate();proc.communicate(timeout=10)
