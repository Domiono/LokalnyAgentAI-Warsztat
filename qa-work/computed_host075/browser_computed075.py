import sys,os,tempfile,json,zipfile,io,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent;base=H.parents[1];sys.path[:0]=[str(base/'qa-work'),str(base/'bob-python')];os.environ['PYTHONPATH']=os.pathsep.join(map(str,(base/'bob-python',base/'qa-work')));os.environ['ANDROID_HOME']='';os.environ['ANDROID_SDK_ROOT']=''
from playwright.sync_api import sync_playwright,expect
from browser_program_pilot070 import server,stop,api
import computed_record075 as computed,collection_form071 as form
fixture=json.loads((H/'manual_fixture.json').read_bytes());expected=form.manual(fixture)
def main():
 native='--native-dpapi' in sys.argv
 if native:assert sys.platform=='win32'
 with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
  w=Path(td).resolve();project=w/'project';project.mkdir();(project/'original.txt').write_bytes(b'untouched');db=w/'memory.db';key=os.urandom(32)
  options={'headless':True}
  if os.environ.get('BOB_PILOT070_CHROMIUM'):options['executable_path']=os.environ['BOB_PILOT070_CHROMIUM']
  browser=pw.chromium.launch(**options);p,url=server(project,db,key,native)
  try:
   assert api(url,'pilot070_program_status',{},False)[0]==403
   page=browser.new_page(accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url)
   def response(suffix):return lambda r:r.request.method=='POST' and r.url.endswith('/api/pilot070_program_'+suffix)
   with page.expect_response(response('status')) as rr:page.locator('#pg070 > summary').click()
   assert rr.value.json()=={'enabled':False,'saved':[]}
   with page.expect_response(response('enable')) as rr:page.locator('#pg-enable').click()
   assert rr.value.json()=={'enabled':True,'saved':[]};page.locator('#pg-goal').fill('Rejestr kosztów farby od powierzchni i stawki, z dodatkiem.');page.locator('#pg-collection-toggle').click()
   page.locator('#pg-collection-title').fill(fixture['title'])
   for i,f in enumerate(fixture['fields'],1):
    if i>1:page.locator('#pg-collection-add').click()
    page.get_by_label('Nazwa pola wpisu '+str(i),exact=True).fill(f['label']);page.get_by_label('Typ pola wpisu '+str(i),exact=True).select_option(f['type'])
   for i,c in enumerate(fixture['computed'],1):
    page.locator('#pg-collection-compute').click();page.get_by_label('Nazwa pola wyliczanego '+str(i),exact=True).fill(c['label']);sel=page.get_by_label('Element wzoru '+str(i),exact=True)
    # Display uses named human field labels, not f1/c1 technical IDs.
    opts=sel.locator('option').all_text_contents();assert 'Metry' in opts and 'Stawka' in opts and not any('f2'==x or 'c1'==x for x in opts)
    for t in c['tokens']:
     sel.select_option(t['kind']+':'+('' if t['kind']=='literal' else t['value']))
     if t['kind']=='literal':page.get_by_label('Liczba stała wzoru '+str(i),exact=True).fill(t['value'])
     page.get_by_role('button',name='Dodaj element wzoru '+str(i),exact=True).click()
   assert page.locator('#pg-collection-computed').inner_text().find('Metry * Stawka')>=0
   page.locator('#pg-collection-param').click();page.get_by_label('Nazwa parametru filtra 1',exact=True).fill('Minimum kosztu');page.get_by_label('Typ parametru filtra 1',exact=True).select_option('liczba')
   for i,o in enumerate(fixture['operations'],1):
    page.locator('#pg-collection-op').click();page.get_by_label('Działanie rejestru '+str(i),exact=True).select_option(o['op']);page.get_by_label('Źródło kroku rejestru '+str(i),exact=True).select_option(o['input'])
    if 'field' in o:page.get_by_label('Pole działania rejestru '+str(i),exact=True).select_option(o['field'])
    if 'parameter' in o:page.get_by_label('Parametr działania rejestru '+str(i),exact=True).select_option(o['parameter']);page.get_by_label('Porównanie rejestru '+str(i),exact=True).select_option(o['relation'])
    if 'direction' in o:page.get_by_label('Kierunek sortowania '+str(i),exact=True).select_option(o['direction'])
    if 'fields' in o:
     for field in o['fields']:
      label=({f'f{j}':v['label'] for j,v in enumerate(fixture['fields'],1)}|{f'c{j}':v['label'] for j,v in enumerate(fixture['computed'],1)})[field];page.get_by_label('Pokaż kolumnę '+label+' w kroku '+str(i),exact=True).check()
   for i,o in enumerate(fixture['outputs'],1):
    page.locator('#pg-collection-output').click();page.get_by_label('Nazwa wyniku rejestru '+str(i),exact=True).fill(o['label']);page.get_by_label('Źródło wyniku rejestru '+str(i),exact=True).select_option(o['ref']);page.get_by_label('Zapis wyniku rejestru '+str(i),exact=True).select_option(o['export'])
   with page.expect_response(response('manual')) as rr:page.locator('#pg-collection-manual').click()
   assert rr.value.json()['status']=='advisory_only',rr.value.text();expect(page.locator('#pg-preview')).to_contain_text('Koszt = (Metry * Stawka)');expect(page.locator('#pg-preview')).to_contain_text('Koszt z dodatkiem = (Koszt * 1.1)')
   page.get_by_label('Nazwa pola wyliczanego 2',exact=True).fill('Zmienione pole');expect(page.locator('#pg-select')).to_be_hidden();page.get_by_label('Nazwa pola wyliczanego 2',exact=True).fill('Koszt z dodatkiem')
   with page.expect_response(response('manual')) as rr:page.locator('#pg-collection-manual').click()
   assert rr.value.json()['status']=='advisory_only'
   with page.expect_response(response('select')) as rr:page.locator('#pg-select').click()
   assert rr.value.json()['saved'] is False
   with page.expect_response(response('keep')) as rr:page.locator('#pg-keep').click()
   kept=rr.value.json();assert kept['anchor']['kind']==computed.KIND;mid=kept['id'];code,raw=api(url,'pilot070_program_download',{'id':mid});assert code==200 and computed.source_goal(raw)==expected
   with page.expect_download() as downloaded:page.get_by_role('button',name='Pobierz źródła ZIP · '+str(mid),exact=True).click()
   assert Path(downloaded.value.path()).read_bytes()==raw
   assert api(url,'chat_archive',{'id':mid})[0]!=200
   assert api(url,'pilot070_program_build',{'id':mid,'confirmation':False})[0]!=200
   stat,body=api(url,'pilot070_program_build',{'id':mid,'confirmation':True});assert stat==200
   st=json.loads(body);assert st['status']=='source_ready' and st['apk_ready'] is False
   assert not errors,errors
  finally:stop(p);browser.close()
  p,url=server(project,db,key,native)
  try:assert api(url,'pilot070_program_download',{'id':mid})==(200,raw)
  finally:stop(p)
  assert (project/'original.txt').read_bytes()==b'untouched'
  print('PASS actual authenticated Chromium manual named tokens + calc graph field references, exact preview, stale form invalidated, opt-in review/keep/exact source download/restart, unchanged project; no inference/SDK signing',flush=True)
if __name__=='__main__':main()
