"""Actual local Chromium UI + exact localhost State/Manifold. Standard Windows gate uses same flow later."""
import json,os,sys,threading,queue,tempfile,shutil,hashlib,base64,urllib.request,urllib.error,subprocess,re
from pathlib import Path
from http.server import HTTPServer
from playwright.sync_api import sync_playwright,expect
D=Path(__file__).resolve().parents[1]
def box(v):return {'form':'box','op':'base','dimensions_cm':v,'center_cm':[0,0,0]}
def cyl(v):return {'form':'cylinder','op':'base','dimensions_cm':v,'center_cm':[0,0,0]}
def form(shape,mat,lo,hi,d):return {'parts':[shape],'material':mat,'min_cm':lo,'max_cm':hi,'holes':0,'checks':[{'origin_cm':[0,0,30],'clear':False,'distance_cm':d}]}
def part(n,o,p,f):return {'name':n,'origin_cm':o,'pivot_cm':p,'form':f}
def contact(l,u,q):return {'lower':l,'upper':u,'samples_cm':q}
METAL=[48,53,60,90,35]
DECK=part('deck',[0,0,2],[2,-3,-2],form(box([60,40,4]),[24,28,30,0,85],[-30,-20,-2],[30,20,2],28))
CENTER=part('central',[0,0,8],[-1,1,-4],form(cyl([8,9,9]),[60,43,22,10,75],[-9,-9,-4],[9,9,4],26))
LEFT=part('left',[-20,0,8],[1,1,-4],form(box([8,10,8]),[30,40,50,10,60],[-4,-5,-4],[4,5,4],26))
RIGHT=part('right',[20,0,8],[1,1,-4],form(box([8,10,8]),METAL,[-4,-5,-4],[4,5,4],26))
REPLACEMENT=form(box([16,16,8]),METAL,[-8,-8,-4],[8,8,4],26)
SOURCE={'assembly':[DECK,CENTER,LEFT],'contacts':[contact('deck','central',[[-5,-4,4],[5,-4,4],[0,5,4]]),contact('deck','left',[[-22,-3,4],[-18,-3,4],[-20,3,4]])]}
def fill_form(p,f):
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
def fill_part(p,q):
 p.locator('#geometry070-component-name').fill(q['name'])
 for lab,values in [('Położenie części',q['origin_cm']),('Punkt obrotu części',q['pivot_cm'])]:
  for axis,v in zip('XYZ',values):p.get_by_label(lab+' '+axis+' (cm)',exact=True).fill(str(v))
 fill_form(p,q['form']);p.locator('#geometry070-assembly-add').click()
def fill_contact(row,e):
 row.get_by_label('Dolna część').select_option(e['lower']);row.get_by_label('Górna część').select_option(e['upper'])
 for j,point in enumerate(e['samples_cm']):
  for axis,v in zip('XYZ',point):row.get_by_label(f'Punkt {j+1} {axis} (cm)',exact=True).fill(str(v))
def resp(p,action,click,code=200):
 with p.expect_response(lambda r:r.url.endswith('/api/'+action),timeout=30000) as ans:click()
 assert ans.value.status==code,ans.value.text();return ans.value.json()
def compound_fields(p,bad=False):
 p.locator('#geometry070-compound-start').click();expect(p.locator('#geometry070-compound')).to_be_visible()
 p.locator('#geometry070-compound-fields').get_by_label('left',exact=True).check()
 for lab,v in zip(['Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'],METAL):p.get_by_label('Wspólny '+lab+' (0–100%)',exact=True).fill(str(v))
 p.get_by_role('button',name='Zastosuj materiał do zaznaczonych',exact=True).click()
 fill_form(p,REPLACEMENT);p.get_by_label('Część do zastąpienia',exact=True).select_option('central');p.get_by_role('button',name='Zastąp wybraną część bryłą z formularza',exact=True).click()
 fill_form(p,RIGHT['form']);p.get_by_label('Nazwa nowej części',exact=True).fill('right')
 for lab,values in [('Położenie nowej części',RIGHT['origin_cm']),('Punkt obrotu nowej części',RIGHT['pivot_cm'])]:
  for axis,v in zip('XYZ',values):p.get_by_label(lab+' '+axis+' (cm)',exact=True).fill(str(v))
 p.get_by_role('button',name='Dodaj bryłę z formularza powyżej',exact=True).click()
 p.locator('#geometry070-compound-contact-add').click()
 points=[[0,0,4],[1,0,4],[0,1,4]] if bad else [[18,-3,4],[22,-3,4],[20,3,4]]
 fill_contact(p.locator('#geometry070-compound-contacts fieldset').nth(0),contact('deck','right',points))
 expect(p.locator('#geometry070-compound-list li')).to_have_count(3)
def main():
 with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
  root=Path(td);os.environ['HOME']=str(root)
  import gui, geometry_gui070 as g
  from agent import Workspace,Memory
  from geometry_desktop_review070 import file_sha
  project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b'preserved')
  class NoModel:
   def complete(self,*a):raise AssertionError('no text model permitted')
  ready=queue.Queue();end=queue.Queue()
  def server_worker():
   m=Memory(str(root/'memory.sqlite'));s=gui.State(Workspace(project),m,NoModel())
   node=Path(shutil.which('node')).resolve();g.install_runtime(s,node,file_sha(node),Path(sys.argv[1]).resolve());s._geometry070_fixture_idle=lambda:True
   srv=HTTPServer(('127.0.0.1',0),gui.Handler);srv.state=s;ready.put((srv,s.token))
   try:srv.serve_forever()
   finally:end.put(s.chat.db.execute("SELECT COUNT(*) FROM chat_messages").fetchone()[0]);srv.server_close();m.db.close()
  thread=threading.Thread(target=server_worker,daemon=True);thread.start();srv,token=ready.get(timeout=10);url=f'http://127.0.0.1:{srv.server_port}'
  browser=None
  try:
   with urllib.request.urlopen(url,timeout=10) as r:page=r.read().decode()
   for i,js in enumerate(re.findall(r'<script[^>]*>(.*?)</script>',page,re.S)):
    f=root/f'page{i}.js';f.write_text(js);subprocess.run([shutil.which('node'),'--check',str(f)],check=True)
   opts={'headless':True,'executable_path':shutil.which('chromium'),'args':['--no-sandbox']}
   browser=pw.chromium.launch(**opts);p=browser.new_page(accept_downloads=True);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept());p.goto(url)
   p.locator('#geometry070-panel summary').click();expect(p.locator('#geometry070-enable')).to_be_enabled();expect(p.locator('#geometry070-controls')).to_be_hidden()
   p.locator('#geometry070-enable').click();expect(p.locator('#geometry070-controls')).to_be_visible()
   p.locator('#geometry070-assembly summary').click()
   for q in SOURCE['assembly']:fill_part(p,q)
   for i,e in enumerate(SOURCE['contacts']):
    p.locator('#geometry070-contact-add').click();fill_contact(p.locator('#geometry070-contact-list fieldset').nth(i),e)
   d=resp(p,'pilot070_geometry_prepare',lambda:p.locator('#geometry070-assembly-prepare').click())
   original=resp(p,'pilot070_geometry_select',lambda:p.locator('#geometry070-select').click());assert original['assembly'] and len(original['assembly_parts'])==3
   expect(p.locator('#geometry070-preview')).to_be_visible();old_preview=p.locator('#geometry070-preview').get_attribute('src')
   p.locator('#geometry070-revision summary').click()
   compound_fields(p,bad=True);d=resp(p,'pilot072_geometry_compound_prepare',lambda:p.locator('#geometry070-compound-prepare').click())
   assert d['material_names']==['left'] and d['new_parts']==['right'] and d['replaced_parts']==['central']
   resp(p,'pilot072_geometry_compound_select',lambda:p.locator('#geometry070-compound-select').click(),400)
   expect(p.locator('#geometry070-compound')).to_be_hidden();expect(p.locator('#geometry070-save')).to_be_visible();assert p.locator('#geometry070-preview').get_attribute('src')==old_preview
   compound_fields(p);d=resp(p,'pilot072_geometry_compound_prepare',lambda:p.locator('#geometry070-compound-prepare').click())
   candidate=resp(p,'pilot072_geometry_compound_select',lambda:p.locator('#geometry070-compound-select').click())
   expect(p.locator('#geometry070-compound-preview')).to_be_visible();expect(p.locator('#geometry070-save')).to_be_hidden();assert p.locator('#geometry070-preview').get_attribute('src')==old_preview
   resp(p,'pilot072_geometry_compound_discard',lambda:p.locator('#geometry070-compound-discard').click());expect(p.locator('#geometry070-save')).to_be_visible();assert p.locator('#geometry070-preview').get_attribute('src')==old_preview
   compound_fields(p);resp(p,'pilot072_geometry_compound_prepare',lambda:p.locator('#geometry070-compound-prepare').click())
   candidate2=resp(p,'pilot072_geometry_compound_select',lambda:p.locator('#geometry070-compound-select').click());assert candidate2['sha']==candidate['sha']
   kept=resp(p,'pilot072_geometry_compound_keep',lambda:p.locator('#geometry070-compound-keep').click());assert kept['sha']==candidate2['sha'] and [x['name'] for x in kept['assembly_parts']]==['deck','central','left','right']
   expect(p.locator('#geometry070-save')).to_be_visible()
   with p.expect_download() as downloaded:p.locator('#geometry070-save').click()
   raw=Path(downloaded.value.path()).read_bytes();assert hashlib.sha256(raw).hexdigest()==kept['sha']
   # Compare actual JVM and desktop exported geometry/material/pivots independently.
   from glb_fit062 import parse
   from world_pbr068 import vecs,refs
   jvm=(D/'java-edited.glb').read_bytes();x,xb=parse(raw);y,yb=parse(jvm);assert x['nodes']==y['nodes'] and x['materials']==y['materials']
   for a,b in zip(x['meshes'],y['meshes']):
    r=a['primitives'][0];s=b['primitives'][0];v=vecs(x,xb[8:],r['attributes']['POSITION'],3);w=vecs(y,yb[8:],s['attributes']['POSITION'],3);assert v==w and refs(x,xb[8:],r,len(v))==refs(y,yb[8:],s,len(w))
   (D/'desktop-edited.glb').write_bytes(raw)
   assert not errors,errors;assert list(project.iterdir())==[project/'keep.txt'] and (project/'keep.txt').read_bytes()==b'preserved'
   p.locator('#geometry070-disable').click();expect(p.locator('#geometry070-controls')).to_be_hidden()
   print('PASS actual local Chromium + localhost State compound append/replace/material review, failed-contact rollback, explicit discard, keep and exact exported GLB matches JVM geometry/indices/materials/pivots',kept['sha'],len(raw),'project untouched; not physical Windows')
  finally:
   if browser:browser.close()
   srv.shutdown();thread.join(10);assert end.get(timeout=10)==0
if __name__=='__main__':main()
