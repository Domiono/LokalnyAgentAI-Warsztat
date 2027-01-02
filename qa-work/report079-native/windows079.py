from pathlib import Path
import tempfile,sys,os,json,hashlib,copy,sqlite3,zipfile,io
from playwright.sync_api import sync_playwright,expect
assert sys.platform=='win32' and os.environ.get('BOB_DISPOSABLE_HISTORY')=='1'
ROOT=Path(__file__).parent.resolve()
BASE=Path(os.environ['BOB_REPORT_EXACT']).resolve(strict=True)
PROOF=Path(os.environ['BOB_REPORT_PROOF']).resolve(strict=True)
sys.path[:0]=[str(BASE/'bob-python'),str(BASE/'qa-work')]
import browser_program_pilot070 as runner
runner.CHILD='''import sys
def net(event,args):
 if event in ("socket.connect","socket.bind"):
  v=args[1]
  if type(v) is not tuple or v[0]!="127.0.0.1":raise PermissionError("QA localhost only")
 if event=="socket.getaddrinfo" and args[0] not in ("127.0.0.1",None):raise PermissionError("QA no DNS")
sys.addaudithook(net)
'''+runner.CHILD
server,stop,api=runner.server,runner.stop,runner.api
import collection_report079 as printable,collection_form071 as form,collection_graph071 as old
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=lambda x:(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
PORTABLE=json.loads((ROOT/'portable-members079.json').read_bytes())
def portable_check(case,data,g):
 expected=PORTABLE[case];assert sha(data)==expected['sha'] and len(data)==expected['bytes']
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert z.testzip() is None and all(i.create_system==3 and i.compress_type==zipfile.ZIP_STORED for i in z.infolist())
  got={i.filename:{'bytes':i.file_size,'crc32':f'{i.CRC:08x}','sha256':sha(z.read(i))} for i in z.infolist()}
  assert got==expected['members']
 for system in (0,3):
  b=printable.packed(g,creator=system,compression=zipfile.ZIP_DEFLATED);before=expected['old_exact_deflated'][str(system)]
  assert len(b)==before['bytes'] and sha(b)==before['sha'] and printable.source_goal(b)==g
  a=printable.anchor(b);assert printable.valid_archive(b,a) and not printable.valid_archive(data,a)
 return True
def response(path):return lambda r:r.request.method=='POST' and r.url.endswith('/api/'+path)
def click(page,button,path):
 with page.expect_response(response(path)) as rr:page.locator(button).click()
 return rr.value
def pg(page,name):return page.locator('#pg-'+name)
def set_label(page,label,value,select=False):
 x=page.get_by_label(label,exact=True);x.select_option(value) if select else x.fill(value)
def make_a(page):
 pg(page,'goal').fill('Rejestr przeglądów wózków, wybrane wpisy i podsumowanie godzin.')
 pg(page,'collection-toggle').click();pg(page,'collection-title').fill('Przeglądy wózków')
 for i,(name,typ) in enumerate([('Wózek','tekst'),('Godziny','liczba'),('Stan','tekst')],1):
  if i>1:pg(page,'collection-add').click()
  set_label(page,f'Nazwa pola wpisu {i}',name);set_label(page,f'Typ pola wpisu {i}',typ,True)
 pg(page,'collection-param').click();set_label(page,'Nazwa parametru filtra 1','Wybrany stan')
 for i,(op,src) in enumerate([('where','records'),('columns','r1'),('sum','r1'),('count','r1')],1):
  pg(page,'collection-op').click();set_label(page,f'Działanie rejestru {i}',op,True);set_label(page,f'Źródło kroku rejestru {i}',src,True)
  if i==1:set_label(page,'Pole działania rejestru 1','f3',True);set_label(page,'Parametr działania rejestru 1','p1',True);set_label(page,'Porównanie rejestru 1','eq',True)
  if i==2:
   page.get_by_label('Pokaż kolumnę Wózek w kroku 2',exact=True).check();page.get_by_label('Pokaż kolumnę Godziny w kroku 2',exact=True).check()
  if i==3:set_label(page,'Pole działania rejestru 3','f2',True)
 for i,(name,ref,ex) in enumerate([('Wykaz godzin','r2','csv'),('Suma godzin','r3','txt'),('Liczba wózków','r4','txt')],1):
  pg(page,'collection-output').click();set_label(page,f'Nazwa wyniku rejestru {i}',name);set_label(page,f'Źródło wyniku rejestru {i}',ref,True);set_label(page,f'Zapis wyniku rejestru {i}',ex,True)
 return {'profile':'collection','title':'Przeglądy wózków','fields':[{'label':'Wózek','type':'tekst'},{'label':'Godziny','type':'liczba'},{'label':'Stan','type':'tekst'}],'parameters':[{'label':'Wybrany stan','type':'tekst'}],'operations':[{'op':'where','input':'records','field':'f3','parameter':'p1','relation':'eq'},{'op':'columns','input':'r1','fields':['f1','f2']},{'op':'sum','input':'r1','field':'f2'},{'op':'count','input':'r1'}],'outputs':[{'label':'Wykaz godzin','ref':'r2','export':'csv'},{'label':'Suma godzin','ref':'r3','export':'txt'},{'label':'Liczba wózków','ref':'r4','export':'txt'}]}
def make_b(page):
 pg(page,'goal').fill('Rejestr dostaw materiału, wybierz kolumny i podsumuj sztuki.')
 pg(page,'collection-toggle').click();pg(page,'collection-title').fill('Dostawy materiału')
 for i,(name,typ) in enumerate([('Materiał','tekst'),('Sztuki','liczba')],1):
  if i>1:pg(page,'collection-add').click()
  set_label(page,f'Nazwa pola wpisu {i}',name);set_label(page,f'Typ pola wpisu {i}',typ,True)
 pg(page,'collection-op').click();set_label(page,'Działanie rejestru 1','sort',True);set_label(page,'Źródło kroku rejestru 1','records',True);set_label(page,'Pole działania rejestru 1','f2',True);set_label(page,'Kierunek sortowania 1','desc',True)
 pg(page,'collection-op').click();set_label(page,'Działanie rejestru 2','sum',True);set_label(page,'Źródło kroku rejestru 2','records',True);set_label(page,'Pole działania rejestru 2','f2',True)
 for i,(name,ref,ex) in enumerate([('Materiał według ilości','r1','csv'),('Razem sztuk','r2','txt')],1):
  pg(page,'collection-output').click();set_label(page,f'Nazwa wyniku rejestru {i}',name);set_label(page,f'Źródło wyniku rejestru {i}',ref,True);set_label(page,f'Zapis wyniku rejestru {i}',ex,True)
 return {'profile':'collection','title':'Dostawy materiału','fields':[{'label':'Materiał','type':'tekst'},{'label':'Sztuki','type':'liczba'}],'parameters':[],'operations':[{'op':'sort','input':'records','field':'f2','direction':'desc'},{'op':'sum','input':'records','field':'f2'}],'outputs':[{'label':'Materiał według ilości','ref':'r1','export':'csv'},{'label':'Razem sztuk','ref':'r2','export':'txt'}]}
def report(page,title,ref,summaries):
 page.get_by_label('Dodaj raport PDF (źródła programu)',exact=True).check()
 set_label(page,'Tytuł raportu PDF',title)
 assert [x.get_attribute('value') for x in pg(page,'collection-report-table').locator('option').all()]==['',ref]
 set_label(page,'Widok tabeli raportu',ref,True)
 for label in summaries:page.get_by_label('Podsumowanie: '+label,exact=True).check()
def state(url):
 code,b=api(url,'pilot070_program_status',{});assert code==200;return json.loads(b)
def submit(page,expected):
 rr=click(page,'#pg-collection-manual','pilot070_program_manual');assert rr.status==200,rr.text();assert rr.request.post_data_json['form']==expected
 a=rr.json();assert a['status']=='advisory_only' and 'Raport PDF' in a['preview'] if 'report'in expected else a['status']=='advisory_only'
 return a
def choose(page,expected):
 a=submit(page,expected);expect(pg(page,'select')).to_be_visible();return a
def rev(page,new,commit):
 pg(page,'revise').click();pg(page,'revision-text').fill('Zmień tytuł raportu PDF.')
 a=click(page,'#pg-revision-begin','pilot076_revision_begin');assert a.status==200 and a.json()['status']=='choose_fields',a.text()
 paths=[f['path'] for f in a.json()['fields']];assert ['report','title'] in paths and ['report','table_ref'] not in paths and ['report','summary_refs'] not in paths
 page.get_by_label('Raport PDF · Tytuł',exact=True).fill(new)
 rr=click(page,'#pg-revision-review','pilot076_revision_review');assert rr.status==200 and rr.json()['status']=='review',rr.text()
 assert rr.json()['diff']==[{'path':['report','title'],'old':'Raport przeglądów','new':new}]
 if commit:
  rr=click(page,'#pg-revision-commit','pilot076_revision_commit');assert rr.status==200 and rr.json()['status']=='advisory_only';expect(pg(page,'preview')).to_contain_text(new)
  return rr.json()
 rr=click(page,'#pg-revision-cancel','pilot076_revision_cancel');assert rr.status==200 and rr.json()['status']=='cancelled';expect(pg(page,'preview')).to_contain_text('Raport przeglądów');expect(pg(page,'select')).to_be_visible()
 return None
def main():
 proof={'scope':'actual Windows installed Edge Chromium + native DPAPI, synthetic project','external_requests_blocked':0,'page_errors':[],'cases':[]}
 with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
  w=Path(td).resolve(strict=True);project=w/'project';project.mkdir();(project/'original.txt').write_bytes(b'untouched');db=w/'memory.db';key=os.urandom(32)
  for k in ('HOME','USERPROFILE','APPDATA'):os.environ[k]=str(w)
  browser_path=Path(os.environ['BOB_REPORT_EDGE']).resolve(strict=True);assert browser_path.name.lower()=='msedge.exe' and sha(browser_path.read_bytes())=='16a60fd58dc3af1437acd28130f0b14e5bdeffb270ab2bebf2be5b40cdf7ff43'
  opt={'headless':True,'executable_path':str(browser_path),'args':['--disable-background-networking','--disable-sync','--disable-default-apps','--no-first-run','--no-default-browser-check']}
  browser=pw.chromium.launch(**opt)
  def page_for(url):
   page=browser.new_page(accept_downloads=True);address=url.split('#')[0]
   def route(x):
    if x.request.url.startswith(address) or x.request.url.startswith('blob:'):x.continue_()
    else:proof['external_requests_blocked']+=1;x.abort()
   page.route('**/*',route);page.on('pageerror',lambda e:proof['page_errors'].append(str(e)));page.goto(url)
   rr=click(page,'#pg070 > summary','pilot070_program_status');assert rr.status==200
   return page,rr.json()
  p,url=server(project,db,key,True)
  try:
   assert api(url,'pilot070_program_status',{},False)[0]==403
   page,status=page_for(url);assert status=={'enabled':False,'saved':[]}
   rr=click(page,'#pg-enable','pilot070_program_enable');assert rr.status==200 and rr.json()=={'enabled':True,'saved':[]}
   a=make_a(page);report(page,'Raport przeglądów','r2',['Suma godzin','Liczba wózków']);aa={**a,'report':{'version':1,'title':'Raport przeglądów','table_ref':'r2','summary_refs':['r3','r4']}}
   approved=choose(page,aa);expect(pg(page,'preview')).to_contain_text('Wykaz godzin');expect(pg(page,'preview')).to_contain_text('Suma godzin, Liczba wózków')
   # Unreviewed form mutation invalidates browser select; source remains absent.
   set_label(page,'Nazwa wyniku rejestru 1','Zmieniony wykaz');expect(pg(page,'select')).to_be_hidden();assert pg(page,'collection-report-table').input_value()=='';assert not page.get_by_label('Podsumowanie: Suma godzin',exact=True).is_checked();assert state(url)['saved']==[]
   set_label(page,'Nazwa wyniku rejestru 1','Wykaz godzin');set_label(page,'Widok tabeli raportu','r2',True);page.get_by_label('Podsumowanie: Suma godzin',exact=True).check();page.get_by_label('Podsumowanie: Liczba wózków',exact=True).check()
   fresh=choose(page,aa)
   assert api(url,'pilot070_program_select',{'token':approved['token'],'graph_sha':approved['graph_sha'],'confirmation':True})[0]!=200
   rev(page,'Tytuł do odrzucenia',False)
   changed=rev(page,'Raport skorygowany',True)
   assert api(url,'pilot070_program_select',{'token':fresh['token'],'graph_sha':fresh['graph_sha'],'confirmation':True})[0]!=200
   rr=click(page,'#pg-select','pilot070_program_select');assert rr.status==200 and not rr.json()['saved'];assert state(url)['saved']==[]
   rr=click(page,'#pg-keep','pilot070_program_keep');assert rr.status==200;kept=rr.json();mid=kept['id'];assert kept['anchor']['kind']==printable.KIND
   expect(page.get_by_role('button',name='Pobierz źródła ZIP · '+str(mid),exact=True)).to_be_visible()
   assert page.get_by_role('button',name='Zbuduj APK testowy · '+str(mid),exact=True).count()==0
   with page.expect_download() as dl:page.get_by_role('button',name='Pobierz źródła ZIP · '+str(mid),exact=True).click()
   data=Path(dl.value.path()).read_bytes();expected=copy.deepcopy(aa);expected['report']['title']='Raport skorygowany';assert printable.source_goal(data)==form.manual(expected);assert data==printable.source_archive(form.manual(expected));assert portable_check('cart-maintenance',data,form.manual(expected))
   assert api(url,'chat_archive',{'id':mid})[0]!=200
   code,b=api(url,'pilot070_program_build',{'id':mid,'confirmation':True});assert code==200 and json.loads(b)['apk_ready'] is False
   assert api(url,'pilot070_program_download',{'id':mid},False)[0]==403
   proof['cases'].append({'case':'cart-maintenance','source_sha':sha(data),'bytes':len(data),'portable_exact_linux_reference':True,'old_exact_deflate_receipts_preserved':True,'exact_manual_serialization':True,'dependency_edit_invalidates':True,'revision_cancel_original':True,'revision_commit_new_title':True,'zero_media_before_keep':True,'source_only_no_build_control':True})
   page.close()
  finally:stop(p)
  p,url=server(project,db,key,True)
  try:
   assert api(url,'pilot070_program_download',{'id':mid})==(200,data)
   page,status=page_for(url);assert status=={'enabled':True,'saved':[mid],'source_only':[mid]}
   b=make_b(page);report(page,'Raport dostaw','r1',['Razem sztuk']);bb={**b,'report':{'version':1,'title':'Raport dostaw','table_ref':'r1','summary_refs':['r2']}}
   choose(page,bb);rr=click(page,'#pg-select','pilot070_program_select');assert not rr.json()['saved'] and state(url)['saved']==[mid]
   rr=click(page,'#pg-discard','pilot070_program_discard');assert rr.status==200 and rr.json()['status']=='discarded';assert state(url)['saved']==[mid]
   # Explicit optional undo: uncheck PDF and submit legacy form unchanged.
   page.get_by_label('Dodaj raport PDF (źródła programu)',exact=True).uncheck();expect(pg(page,'collection-report-options')).to_be_hidden()
   aa=choose(page,b);rr=click(page,'#pg-select','pilot070_program_select');assert rr.status==200 and not rr.json()['saved']
   rr=click(page,'#pg-keep','pilot070_program_keep');assert rr.status==200;other=rr.json()['id'];assert rr.json()['anchor']['kind']=='collection_flow071'
   code,legacy=api(url,'pilot070_program_download',{'id':other});assert code==200 and legacy==old.source_archive(form.manual(b))
   # Re-enable, choose independently reviewed parameters again; exact source report.
   report(page,'Raport dostaw','r1',['Razem sztuk']);choose(page,bb);rr=click(page,'#pg-select','pilot070_program_select');assert rr.status==200 and not rr.json()['saved']
   rr=click(page,'#pg-keep','pilot070_program_keep');assert rr.status==200;mid2=rr.json()['id'];code,bdata=api(url,'pilot070_program_download',{'id':mid2});assert code==200 and bdata==printable.source_archive(form.manual(bb));assert portable_check('materials-intake',bdata,form.manual(bb))
   proof['cases'].append({'case':'materials-intake','source_sha':sha(bdata),'bytes':len(bdata),'portable_exact_linux_reference':True,'old_exact_deflate_receipts_preserved':True,'exact_manual_serialization':True,'discard_keeps_prior':True,'optional_undo_legacy_exact':True,'legacy_sha':sha(legacy),'restart_exact_prior':True})
   page.close()
  finally:stop(p);browser.close()
  p,url=server(project,db,key,True)
  try:
   assert api(url,'pilot070_program_download',{'id':mid})==(200,data) and api(url,'pilot070_program_download',{'id':mid2})==(200,bdata)
  finally:stop(p)
  foreign=w/'foreign-project';foreign.mkdir();p,url=server(foreign,db,key,True)
  try:assert api(url,'pilot070_program_download',{'id':mid})[0]!=200 and api(url,'pilot070_program_download',{'id':mid2})[0]!=200
  finally:stop(p)
  assert {x.name:x.read_bytes() for x in project.iterdir()}=={'original.txt':b'untouched'}
  assert not proof['page_errors'],proof['page_errors']
  assert proof['external_requests_blocked']==0,proof['external_requests_blocked']
  assert sha(browser_path.read_bytes())=='16a60fd58dc3af1437acd28130f0b14e5bdeffb270ab2bebf2be5b40cdf7ff43'
  proof.update(status='PASS_ACTUAL_WINDOWS_EDGE_DPAPI_MANUAL_REPORT',same_owner_restart=True,both_portable_sources_reopened=True,wrong_owner_held=True,project_unchanged=True,source_only=True,no_apk=True,no_model=True,synthetic_loopback=True)
  (PROOF/'report079-windows-summary.txt').write_bytes(raw(proof));print(json.dumps(proof,ensure_ascii=False,indent=2))
main()
