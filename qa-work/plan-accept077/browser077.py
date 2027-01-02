"""Inert native standard Windows Chrome QA; actual visible controls, synthetic only."""
import sys,os,tempfile,json,sqlite3,hashlib,zipfile,io,urllib.parse
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect,TimeoutError as PlaywrightTimeoutError,Error as PlaywrightError
from host077 import server,stop,api,intercept_local,H
import docx_program069 as doc,native_calc069 as calc,native_form069 as form,native_timer069 as timer,native_composed_form069 as compose,native_compose_intent069 as ci
CASES=json.loads((H/'cases.json').read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
def snapshot(db):
 with closing(sqlite3.connect(str(db),timeout=10)) as c:return {t:c.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall() for t in ('chat_messages','chat_anchors','chat_media','chat_options','chat_runs')}
def count(db):return len(snapshot(db)['chat_media'])
def response(name):return lambda r:r.request.method=='POST' and r.url.endswith('/api/'+name)
def click(page,locator,name,status=200):
 with page.expect_response(response(name),timeout=30000) as ready:locator.click()
 assert ready.value.status==status,(name,ready.value.status,status)
 return ready.value.json()
def state(url):
 status,raw=api(url,'chat_history',{});assert status==200;return json.loads(raw)['history']
def card(url):
 r=state(url)[-1]['plan_accept077'];assert r['source_only'] is True and r['label']=='Przygotuj źródła';return r
def request(url,c,choice='source',draft='',confirmation=True):return api(url,'chat_plan_accept077',{'token':c['token'],'choice':choice,'confirmation':confirmation,'draft':draft,'turn_epoch068':c['epoch']})
def last(page):return page.locator('#chat-history .bubble.assistant').last
def action(page,name):return last(page).get_by_role('button',name=name,exact=True)
def send(page,text,expected):
 page.locator('#chat-input').fill(text);page.locator('#turn-ceiling071').select_option('local_only')
 with page.expect_response(response('chat_stream'),timeout=30000) as ready:page.locator('#chat-send').click()
 assert ready.value.status==200
 expect(page.locator('#chat-history .bubble.user').last).to_contain_text(text,timeout=30000);expect(last(page)).to_contain_text(expected,timeout=30000);expect(page.locator('#chat-send')).to_be_enabled(timeout=30000)
def load(browser,url,errors,external,trace):
 page=browser.new_page(accept_downloads=True);intercept_local(page,url,external);page.on('pageerror',lambda e:errors.append(type(e).__name__))
 def req(r):
  p=urllib.parse.urlsplit(r.url).path
  if r.method=='POST' and p in ('/api/chat_plan_accept077','/api/chat_app_archive069'):
   data=r.post_data_json;trace.append({'route':p.rsplit('/',1)[1],'choice':data.get('choice'),'apk':data.get('apk')})
 page.on('request',req)
 with page.expect_response(response('chat_history'),timeout=30000) as ready:page.goto(url,wait_until='domcontentloaded')
 assert ready.value.status==200;expect(page.locator('#chat-input')).to_be_visible();expect(page.locator('#chat-send')).to_be_enabled(timeout=30000);return page

def expected_source(kind,plan):
 if kind=='docx':return doc,doc.source_archive()
 if kind=='calc':return calc,calc.source_archive(plan['formula'])
 if kind=='timer':return timer,timer.source_archive(plan['presets'])
 if kind=='form':return form,form.source_archive(plan['fields'])
 if kind=='composed_form':return compose,compose.source_archive(ci.spec_for(plan['fields'],plan['implicit'],plan['result'],plan['formula']))
 raise AssertionError('unexpected kind')

def main():
 assert sys.platform=='win32' and '--native-dpapi' in sys.argv
 from private_experience070 import Dpapi
 assert Dpapi().available
 fixture_root=Path(os.environ['BOB_PLAN077_FIXTURE_ROOT']).resolve(strict=True);assert fixture_root.is_dir()
 for k in ('TEMP','TMP','TMPDIR'):os.environ[k]=str(fixture_root)
 out={};proof=[];errors=[];external=[];trace=[];child=None
 with tempfile.TemporaryDirectory(dir=fixture_root) as td,sync_playwright() as pw:
  w=Path(td).resolve(strict=True);project=w/'project';project.mkdir();f=project/'keep.txt';f.write_bytes(b'unchanged synthetic');db=w/'memory.db';downloads=w/'downloads';downloads.mkdir()
  exe=Path(os.environ['BOB_PLAN077_BROWSER_EXE']).resolve(strict=True);expected_sha=os.environ['BOB_PLAN077_BROWSER_SHA256'];version=os.environ['BOB_PLAN077_BROWSER_VERSION'];allowed={str((Path(os.environ[k])/'Google'/'Chrome'/'Application'/'chrome.exe').resolve()).casefold() for k in ('ProgramFiles','ProgramFiles(x86)','ProgramW6432') if os.environ.get(k)}
  assert str(exe).casefold() in allowed and exe.is_file() and not exe.is_symlink() and sha(exe.read_bytes())==expected_sha
  browser=pw.chromium.launch(headless=True,executable_path=str(exe),args=['--disable-background-networking','--disable-component-update','--no-first-run','--disable-default-apps','--disable-sync','--no-default-browser-check','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
  try:
   assert browser.version==version;child,url=server(project,db);assert api(url,'chat_plan_accept077',{},False,True)[0]==403
   page=load(browser,url,errors,external,trace)
   for c in CASES[:6]:
    n=count(db);exports=sum(x['route']=='chat_app_archive069' for x in trace)
    send(page,c['goal'],'Ustalony cel:');initial=card(url);assert initial['goal']==c['goal'];expect(action(page,'Przygotuj źródła')).to_be_visible();assert count(db)==n
    with closing(sqlite3.connect(str(db),timeout=10)) as conn:plan=json.loads(conn.execute('SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1').fetchone()[0])
    send(page,c['follow'],'Niczego nie uruchomiłem.');fresh=card(url);assert fresh['goal']==c['goal'] and fresh['token']!=initial['token'] and request(url,initial)[0]==400 and count(db)==n
    page.locator('#chat-input').fill('Niewysłana poprawka');trace_before=len(trace);action(page,'Przygotuj źródła').click();expect(last(page)).to_contain_text('Masz rozpoczętą wiadomość');expect(page.locator('#chat-input')).to_have_value('Niewysłana poprawka');assert len(trace)==trace_before and count(db)==n;page.locator('#chat-input').fill('')
    assert sum(x['route']=='chat_app_archive069' for x in trace)==exports
    r=click(page,action(page,'Przygotuj źródła'),'chat_plan_accept077');expect(page.locator('#chat-send')).to_be_enabled(timeout=30000);item=r['history'][-1]['app_archive069'];assert item['state']=='source_ready' and count(db)==n+1;assert request(url,fresh)[0]==400
    # Explicit independent export of exact persisted source, not a build.
    links=last(page).get_by_role('link',name='Zapisz źródła',exact=False);expect(links).to_have_count(1)
    with page.expect_download(timeout=30000) as download:links.click()
    dest=downloads/(c['id']+'.zip');download.value.save_as(dest);raw=dest.read_bytes();mod,expected=expected_source(c['type'],plan)
    with closing(sqlite3.connect(str(db),timeout=10)) as conn:
     persisted,anchor=conn.execute('SELECT m.archive,a.detail FROM chat_media m JOIN chat_anchors a ON a.message_id=m.message_id WHERE m.message_id=?',(item['id'],)).fetchone()
    assert raw==persisted==expected and mod.valid_archive(raw,json.loads(anchor)) and zipfile.ZipFile(io.BytesIO(raw)).testzip() is None
    assert sum(x['route']=='chat_app_archive069' for x in trace)==exports+1
    proof.append({'id':c['id'],'bytes':len(raw),'sha256':sha(raw),'exact_source':True,'preclick_zero':True});print('QA_PLAN_STAGE '+c['id'],flush=True)
   # Explicit dismiss makes no source or chat mutation; old token held.
   send(page,'Czy możesz zrobić kalkulator na Androida: rata razy okres?','Ustalony cel:');old=card(url);before=snapshot(db);r=click(page,action(page,'Nie teraz'),'chat_plan_accept077');assert r['plan_accept077_dismissed'] and snapshot(db)==before and request(url,old)[0]==400;expect(action(page,'Przygotuj źródła')).to_have_count(0);print('QA_PLAN_STAGE dismiss',flush=True)
   # Actual DPAPI-protected independent peer advisory, never consumed by old plan card.
   send(page,'Czy możesz zrobić formularz na Androida: Numer tekst, Ilość liczba?','Ustalony cel:');old=card(url);before=count(db);peer=load(browser,url,errors,external,trace)
   peer.locator('#pg070 > summary').click();expect(peer.locator('#pg-enable')).to_be_enabled(timeout=30000);click(peer,peer.locator('#pg-enable'),'pilot070_program_enable');expect(peer.locator('#pg-controls')).to_be_visible()
   peer.locator('#pg-goal').fill('Pokaż wiersze z notatek');peer.locator('#pg-doc-toggle').click();peer.locator('#pg-doc-title').fill('Wiersze notatek');peer.get_by_label('Nazwa dokumentu 1',exact=True).fill('Notatki');peer.get_by_label('Format dokumentu 1',exact=True).select_option('text')
   peer.locator('#pg-doc-op').click();peer.get_by_label('Działanie dokumentu 1',exact=True).select_option('lines');peer.locator('#pg-doc-output').click();peer.get_by_label('Nazwa wyniku dokumentów 1',exact=True).fill('Wiersze');peer.get_by_label('Źródło wyniku dokumentów 1',exact=True).select_option('r1')
   plan=click(peer,peer.locator('#pg-doc-manual'),'pilot070_program_manual');assert plan['status']=='advisory_only' and count(db)==before;peer_state=snapshot(db);assert request(url,old)[0]==400 and snapshot(db)==peer_state
   with closing(sqlite3.connect(str(w/'private-localappdata/LocalAgentAI/private-agent070/program-pilot.sqlite'))) as conn:
    phase,size=conn.execute('SELECT phase,length(envelope) FROM key_state WHERE id=1').fetchone();assert phase=='enabled' and size>32
   click(peer,peer.locator('#pg-discard'),'pilot070_program_discard');peer.close();assert request(url,old)[0]==400 and count(db)==before;page.close();page=load(browser,url,errors,external,trace);print('QA_PLAN_STAGE dpapi_peer_stale',flush=True)
   # Real clear UI, no forced hidden clicks; no stale action after reset.
   send(page,'Czy możesz zrobić minutnik na Androida: Chłodzenie 17 minut?','Ustalony cel:');old=card(url)
   if not page.locator('#chat-clear').is_visible():page.locator('#tools-toggle').click()
   expect(page.locator('#chat-clear')).to_be_visible();page.once('dialog',lambda dialog:dialog.accept());click(page,page.locator('#chat-clear'),'chat_clear')
   if not page.locator('#chat-page').is_visible():page.locator('#tools-toggle').click()
   expect(page.locator('#chat-page')).to_be_visible();assert request(url,old)[0]==400 and not state(url);print('QA_PLAN_STAGE reset',flush=True)
   # Actual restart same project/DB retains literal history but no volatile authority.
   restart_phase='restart_send'
   try:
    restart_phase='restart_send';print('QA_PLAN_RESTART '+restart_phase,flush=True)
    send(page,'Czy możesz zrobić formularz na Androida: Magazyn tekst, Liczba liczba?','Ustalony cel:')
    restart_phase='restart_card';print('QA_PLAN_RESTART '+restart_phase,flush=True)
    old=card(url)
    restart_phase='restart_snapshot';print('QA_PLAN_RESTART '+restart_phase,flush=True)
    before=snapshot(db)
    restart_phase='restart_page_close';print('QA_PLAN_RESTART '+restart_phase,flush=True)
    page.close()
    restart_phase='restart_child_stop';print('QA_PLAN_RESTART '+restart_phase,flush=True)
    ended,child=child,None;stop(ended);assert ended.poll()==0
    restart_phase='restart_child_start';print('QA_PLAN_RESTART '+restart_phase,flush=True)
    child,url=server(project,db)
    restart_phase='restart_page_load';print('QA_PLAN_RESTART '+restart_phase,flush=True)
    page=load(browser,url,errors,external,trace)
    restart_phase='restart_history';print('QA_PLAN_RESTART '+restart_phase,flush=True)
    assert snapshot(db)==before and 'plan_accept077' not in state(url)[-1]
    restart_phase='restart_card_absent';print('QA_PLAN_RESTART '+restart_phase,flush=True)
    expect(action(page,'Przygotuj źródła')).to_have_count(0)
    restart_phase='restart_stale_request';print('QA_PLAN_RESTART '+restart_phase,flush=True)
    assert request(url,old)[0]==400
   except BaseException as e:
    # Exact fixed classes only; never exception messages, repr, traceback or paths.
    code=next((code for typ,code in ((AssertionError,'ASSERTION'),(TimeoutError,'TIMEOUT'),(PlaywrightTimeoutError,'BROWSER_TIMEOUT'),(PlaywrightError,'BROWSER_ERROR'),(sqlite3.OperationalError,'SQLITE_OPERATIONAL'),(sqlite3.DatabaseError,'SQLITE_DATABASE'),(FileNotFoundError,'FILE_NOT_FOUND'),(PermissionError,'PERMISSION'),(OSError,'OS_ERROR'),(RuntimeError,'RUNTIME'),(KeyError,'KEY'),(ValueError,'VALUE'),(TypeError,'TYPE')) if type(e) is typ),'OTHER')
    print('QA_PLAN_RESTART_FAIL '+restart_phase+' '+code,flush=True);raise
   print('QA_PLAN_STAGE restart',flush=True)
   assert f.read_bytes()==b'unchanged synthetic' and list(project.iterdir())==[f];assert not errors and not external;assert sha(exe.read_bytes())==expected_sha
   page.close();ended,child=child,None;stop(ended);assert ended.poll()==0
   out={'actual_system_chromium':True,'browser_sha256':expected_sha,'browser_version':version,'native_dpapi_peer':True,'sources':proof,'source_count':len(proof),'actual_source_clicks':len([x for x in trace if x['route']=='chat_plan_accept077' and x['choice']=='source']),'actual_source_exports':len([x for x in trace if x['route']=='chat_app_archive069']),'stale_draft_dismiss_peer_reset_restart_held':True,'model_calls':0,'build_calls':0,'external_page_requests':len(external),'page_errors':len(errors),'owned_child_reaped':True}
  finally:
   if child is not None:stop(child,expected=False)
   browser.close()
 assert not Path(td).exists();out['fixture_temp_absent']=True;assert out['source_count']==out['actual_source_clicks']==out['actual_source_exports']==6
 print(json.dumps(out,ensure_ascii=False,sort_keys=True));print('PASS actual installed Windows Chromium typed source-only goal continuation, exact ZIP/export and DPAPI peer stale; no APK/inference/project mutation.')
if __name__=='__main__':main()
