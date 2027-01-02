"""PROPOSED actual browser UI on exact Bob; Windows DPAPI opt-in, no model injection."""
import sys,os,tempfile,json,zipfile,io,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from browser_computed075 import server,stop,api,intercept_local
import collection_graph071 as g
import collection_program071 as app
os.environ["ANDROID_HOME"]="";os.environ["ANDROID_SDK_ROOT"]=""
def main():
 native='--native-dpapi' in sys.argv
 if native:assert sys.platform=='win32'
 with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
  w=Path(td).resolve();project=w/'project';project.mkdir();(project/'original.txt').write_bytes(b'untouched');db=w/'memory.db';key=os.urandom(32)
  opt={'headless':True,'args':['--disable-background-networking','--disable-component-update','--no-first-run','--disable-default-apps','--disable-sync','--no-default-browser-check']}
  if os.environ.get('BOB_PILOT070_CHROMIUM'):opt['executable_path']=os.environ['BOB_PILOT070_CHROMIUM']
  browser=pw.chromium.launch(**opt);browser_version=browser.version;p,url=server(project,db,key,native)
  try:
   page=browser.new_page(accept_downloads=True);errors=[];external=[];intercept_local(page,url,external);page.on('pageerror',lambda e:errors.append(str(e)));
   with page.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/api/chat_history'),timeout=60000) as ready:page.goto(url,wait_until='domcontentloaded')
   assert ready.value.status==200
   def response(suffix):return lambda r:r.request.method=='POST' and r.url.endswith('/api/pilot070_program_'+suffix)
   with page.expect_response(response('status')) as rr:page.locator('#pg070 > summary').click()
   assert rr.value.json()=={'enabled':False,'saved':[]}
   with page.expect_response(response('enable')) as rr:page.locator('#pg-enable').click()
   assert rr.value.json()=={'enabled':True,'saved':[]}
   page.locator('#pg-goal').fill('Rejestr rowerów, wyszukiwanie i suma opłat');page.locator('#pg-collection-toggle').click()
   page.get_by_label('Filtrowanie',exact=True).check();page.get_by_label('Sumowanie',exact=True).check()
   with page.expect_response(response('prepare')) as rr:page.locator('#pg-prepare').click()
   assert rr.value.json()['status']=='clarify' and rr.value.json()['profile']=='collection'
   expect(page.locator('#pg-collection-form')).to_be_visible()
   page.locator('#pg-collection-title').fill('Rejestr rowerów')
   page.get_by_label('Nazwa pola wpisu 1',exact=True).fill('Rower')
   page.locator('#pg-collection-add').click();page.get_by_label('Nazwa pola wpisu 2',exact=True).fill('Opłata');page.get_by_label('Typ pola wpisu 2',exact=True).select_option('liczba')
   page.locator('#pg-collection-param').click();page.get_by_label('Nazwa parametru filtra 1',exact=True).fill('Szukana nazwa')
   page.locator('#pg-collection-op').click();page.get_by_label('Działanie rejestru 1',exact=True).select_option('where');page.get_by_label('Źródło kroku rejestru 1',exact=True).select_option('records');page.get_by_label('Pole działania rejestru 1',exact=True).select_option('f1');page.get_by_label('Parametr działania rejestru 1',exact=True).select_option('p1');page.get_by_label('Porównanie rejestru 1',exact=True).select_option('contains')
   page.locator('#pg-collection-op').click();page.get_by_label('Działanie rejestru 2',exact=True).select_option('sum');page.get_by_label('Źródło kroku rejestru 2',exact=True).select_option('r1');page.get_by_label('Pole działania rejestru 2',exact=True).select_option('f2')
   page.locator('#pg-collection-output').click();page.get_by_label('Nazwa wyniku rejestru 1',exact=True).fill('Łącznie');page.get_by_label('Źródło wyniku rejestru 1',exact=True).select_option('r2');page.get_by_label('Zapis wyniku rejestru 1',exact=True).select_option('txt')
   with page.expect_response(response('manual')) as rr:page.locator('#pg-collection-manual').click()
   assert rr.value.json()['status']=='advisory_only';expect(page.locator('#pg-preview')).to_contain_text('Zsumuj Opłata')
   page.locator('#pg-goal').fill('Zmieniony cel');expect(page.locator('#pg-select')).to_be_hidden()
   page.locator('#pg-goal').fill('Rejestr rowerów, wyszukiwanie i suma opłat')
   with page.expect_response(response('manual')) as rr:page.locator('#pg-collection-manual').click()
   assert rr.value.json()['status']=='advisory_only'
   with page.expect_response(response('select')) as rr:page.locator('#pg-select').click()
   assert rr.value.json()['saved'] is False
   with page.expect_response(response('keep')) as rr:page.locator('#pg-keep').click()
   kept=rr.value.json();assert kept['anchor']['kind']=='collection_flow071';mid=kept['id']
   code,raw=api(url,'pilot070_program_download',{'id':mid});assert code==200
   assert g.source_goal(raw)['nodes'][-1]=={'id':'r2','op':'sum','input':'r1','field':'f2'}
   assert api(url,'chat_archive',{'id':mid})[0]!=200
   assert api(url,'pilot070_program_build',{'id':mid,'confirmation':False})[0]!=200
   stat,body=api(url,'pilot070_program_build',{'id':mid,'confirmation':True});assert stat==200
   st=json.loads(body);assert st['status']=='source_ready' and st['apk_ready'] is False
   assert not errors and not external,(errors,external)
  finally:stop(p);browser.close()
  p,url=server(project,db,key,native)
  try:assert api(url,'pilot070_program_download',{'id':mid})==(200,raw)
  finally:stop(p)
  assert (project/'original.txt').read_bytes()==b'untouched'
  print(json.dumps({'actual_chromium':browser_version,'source_kind':'collection_flow071','source_sha':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'goal':g.source_goal(raw),'restart_exact':True,'unauthorized_build_held':True,'no_sdk_apk_ready':False},ensure_ascii=False,sort_keys=True));
  print('PASS actual browser visual collection form, no-model fallback, selected profile, stale review hide, explicit source keep, unauthorized build refused, restart')
if __name__=='__main__':main()
