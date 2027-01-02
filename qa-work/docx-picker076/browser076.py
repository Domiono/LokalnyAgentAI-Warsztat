"""Actual installed system Chromium filechooser event, synthetic files only.
No physical human OS-dialog interaction claim, no model inference.
"""
import sys,os,tempfile,json,sqlite3,hashlib,urllib.parse
from contextlib import closing
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from host076 import server,stop,api,intercept_local,cases,H
def sha(raw):return hashlib.sha256(raw).hexdigest()
def table(db,t):
 with closing(sqlite3.connect(str(db),timeout=10)) as c:return c.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall()
def snapshot(db):return {t:table(db,t) for t in ('chat_messages','chat_anchors','chat_options','chat_media','chat_runs')}
def response(name):return lambda r:r.request.method=='POST' and r.url.endswith('/api/'+name)
def result(r,status=200):assert r.status==status,(r.status,status);return r.json()
def click(page,selector,route,status=200):
 with page.expect_response(response(route),timeout=30000) as ready:page.locator(selector).click()
 return result(ready.value,status)
def load(browser,url,errors,external,trace):
 page=browser.new_page();intercept_local(page,url,external);page.on('pageerror',lambda e:errors.append(str(e)))
 def req(r):
  u=urllib.parse.urlsplit(r.url)
  if not u.path.startswith('/api/docx076_'):return
  name=u.path.rsplit('/',1)[1]
  if name=='docx076_attach_bytes':
   raw=r.post_data_buffer;assert isinstance(raw,bytes)
   trace.append({'route':name,'bytes':len(raw),'sha256':sha(raw),'declared_sha':r.headers.get('x-bob-docx-sha256'),'origin':u.hostname})
  elif name=='docx076_offer_attachment':
   fields=r.post_data_json;assert set(fields)=={'name','size','confirmation'} and fields['confirmation'] is True
   trace.append({'route':name,'name':fields['name'],'size':fields['size']})
  else:trace.append({'route':name})
 page.on('request',req)
 with page.expect_response(response('chat_history'),timeout=30000) as ready:page.goto(url,wait_until='domcontentloaded')
 assert ready.value.status==200
 return page
def choose(page,file,trace):
 before=len(trace)
 with page.expect_file_chooser(timeout=30000) as chooser:page.locator('#docx076-choose').click()
 chosen=chooser.value;assert not chosen.is_multiple()
 with page.expect_response(response('docx076_offer_attachment'),timeout=30000) as ready:chosen.set_files(str(file))
 offer=result(ready.value);assert offer['phase']=='attachment_offered' and offer['selected_name']==file.name and offer['size']==file.stat().st_size and not offer['did_read'] and 'path' not in offer
 expect(page.locator('#docx076-read')).to_be_visible();expect(page.locator('#docx076-read')).to_be_enabled()
 assert trace[before:]==[{'route':'docx076_offer_attachment','name':file.name,'size':file.stat().st_size}]
 return offer
def read(page,fixed,trace,status=200):
 before=len(trace);p=click(page,'#docx076-read','docx076_attach_bytes',status)
 seen=trace[before:];assert seen==[{'route':'docx076_attach_bytes','bytes':fixed['bytes'],'sha256':fixed['sha256'],'declared_sha':fixed['sha256'],'origin':'127.0.0.1'}]
 if status==200:
  assert p['phase']=='preview' and p['did_read'] and p['source_kind']=='browser_snapshot' and 'path' not in p and [b['text'] for b in p['receipt']['blocks']]==fixed['body']
  expect(page.locator('#docx076-result')).to_contain_text(fixed['sha256'])
  for text in fixed['body']:expect(page.locator('#docx076-result')).to_contain_text(text)
  expect(page.locator('#docx076-accept')).to_be_visible()
 return p
def accept(page,p):
 a=click(page,'#docx076-accept','docx076_accept')
 assert a['phase']=='accepted' and a['receipt']==p['receipt'] and a['did_read'] is False
 expect(page.locator('#docx076-status')).to_contain_text('nie aktualny stan pliku na dysku')
 expect(page.locator('#docx076-question')).to_be_visible();return a
def question(page,q,prior,status=200):
 page.locator('#chat-input').fill(q)
 x=click(page,'#docx076-question','docx076_question',status)
 expect(page.locator('#chat-input')).to_have_value(q)
 if status==200:
  assert x['question']==q and x['receipt']==prior['receipt'] and x['semantic_answer'] is None and x['did_read'] is False and x['dispatched'] is False
  expect(page.locator('#docx076-result')).to_contain_text(q)
  expect(page.locator('#docx076-status')).to_contain_text('nie aktualnej wersji na dysku')
 return x
def send(page,text):
 page.locator('#chat-input').fill(text);page.locator('#turn-ceiling071').select_option('local_only');page.locator('#chat-send').click()
 expect(page.locator('#chat-history')).to_contain_text('96',timeout=30000);expect(page.locator('#chat-send')).to_be_enabled(timeout=30000)
def checkpoint(stage):
 print("QA_DOCX_STAGE "+stage,flush=True)
def main():
 assert sys.platform=='win32' and '--native-dpapi' in sys.argv
 fixture_root=os.environ.get('BOB_DOCX076_FIXTURE_ROOT');assert fixture_root and Path(fixture_root).resolve(strict=True).is_dir()
 for k in ('TEMP','TMP','TMPDIR'):os.environ[k]=fixture_root
 with tempfile.TemporaryDirectory(dir=fixture_root) as td,sync_playwright() as pw:
  w=Path(td).resolve(strict=True);project=w/'project';project.mkdir();db=w/'memory.db'
  selected={}
  for k in ('a','b','external'):
   folder=w/('selected-'+k);folder.mkdir();f=folder/cases['filename'];raw=(H/('fixture-'+k+'.docx')).read_bytes();assert len(raw)==cases[k]['bytes'] and sha(raw)==cases[k]['sha256'];f.write_bytes(raw);selected[k]=f
  path=project/'scope.docx';path.write_bytes(selected['b'].read_bytes());before={k:sha(f.read_bytes()) for k,f in selected.items()}
  exe=Path(os.environ['BOB_DOCX076_BROWSER_EXE']).resolve(strict=True);expected_sha=os.environ['BOB_DOCX076_BROWSER_SHA256'];expected_version=os.environ['BOB_DOCX076_BROWSER_VERSION']
  allowed={str((Path(os.environ[k])/'Google'/'Chrome'/'Application'/'chrome.exe').resolve()).casefold() for k in ('ProgramFiles','ProgramFiles(x86)','ProgramW6432') if os.environ.get(k)}
  assert str(exe).casefold() in allowed and exe.is_file() and not exe.is_symlink() and sha(exe.read_bytes())==expected_sha
  opt={'headless':True,'executable_path':str(exe),'args':['--disable-background-networking','--disable-component-update','--no-first-run','--disable-default-apps','--disable-sync','--no-default-browser-check','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']}
  browser=pw.chromium.launch(**opt);errors=[];external=[];trace=[];p=None
  try:
   assert browser.version==expected_version
   p,url=server(project,db);assert api(url,'docx076_status',{},False)[0]==403
   page=load(browser,url,errors,external,trace);initial=snapshot(db);count=len(trace)
   # Real browser filechooser event, simulated cancellation by empty selection.
   with page.expect_file_chooser(timeout=30000) as cancel:page.locator('#docx076-choose').click()
   cancel.value.set_files([]);page.wait_for_timeout(250)
   assert len(trace)==count and snapshot(db)==initial
   offered=choose(page,selected['a'],trace);before_cancel=len([v for v in trace if v['route']=='docx076_attach_bytes'])
   click(page,'#docx076-discard','docx076_discard');assert len([v for v in trace if v['route']=='docx076_attach_bytes'])==before_cancel and snapshot(db)==initial
   expect(page.locator('#docx076-read')).to_be_hidden()
   checkpoint("chooser_cancel_discard_no_bytes")
   choose(page,selected['a'],trace);assert snapshot(db)==initial
   first=read(page,cases['a'],trace);a=accept(page,first)
   q=question(page,cases['question'],a);q2=question(page,cases['second_question'],q);assert q2['question_number']==2 and snapshot(db)==initial
   checkpoint("large_attachment_questions")
   # Identical basename, different explicitly selected bytes; old receipt stale.
   choose(page,selected['b'],trace);second=read(page,cases['b'],trace)
   assert second['selected_name']==first['selected_name'] and second['receipt']['source_sha']!=first['receipt']['source_sha']
   assert api(url,'docx076_question',{'token':q2['token'],'question':'Stary wybór?','confirmation':True})[0]==400
   b=accept(page,second);assert snapshot(db)==initial
   click(page,'#docx076-discard','docx076_discard');expect(page.locator('#docx076-result')).to_be_empty()
   # Unsupported external relationship is actual selected document refusal.
   choose(page,selected['external'],trace);read(page,cases['external'],trace,400);expect(page.locator('#docx076-result')).to_be_empty()
   checkpoint("same_name_reselect_external_hold")
   # Prior path workflow: actual Windows NTFS snapshot, exact source unchanged.
   page.locator('#docx076-path').fill('scope.docx');click(page,'#docx076-offer','docx076_offer')
   path_p=click(page,'#docx076-read','docx076_read');assert path_p['source_kind']=='project_path' and path_p['receipt']['source_sha']==cases['b']['sha256']
   path_a=click(page,'#docx076-accept','docx076_accept');assert path_a['did_read'] is True
   page.locator('#chat-input').fill('Czy to ten dokument?');x=click(page,'#docx076-question','docx076_question');assert x['did_read'] is True and x['receipt']==path_p['receipt']
   click(page,'#docx076-discard','docx076_discard');assert snapshot(db)==initial
   checkpoint("native_ntfs_path")
   # Peer tab actual independent ordinary calculation invalidates old token.
   choose(page,selected['a'],trace);old=accept(page,read(page,cases['a'],trace))
   peer=load(browser,url,errors,external,trace);send(peer,cases['arithmetic']);oldhist=snapshot(db)
   question(page,'Wracamy do źródła?',old,400);expect(page.locator('#docx076-result')).to_be_empty();assert snapshot(db)==oldhist
   checkpoint("peer_ordinary_stale_held")
   # Reload current window after peer epoch changed.
   page.close();page=load(browser,url,errors,external,trace)
   choose(page,selected['b'],trace);old=accept(page,read(page,cases['b'],trace))
   # Existing program review UI provisions real native DPAPI owner. Never creates source.
   with peer.expect_response(response('pilot070_program_status'),timeout=30000) as r:peer.locator('#pg070 > summary').click()
   assert result(r.value)=={'enabled':False,'saved':[]}
   assert click(peer,'#pg-enable','pilot070_program_enable')['enabled']
   peer.locator('#pg-goal').fill(cases['peer_goal']);peer.locator('#pg-doc-toggle').click()
   peer.locator('#pg-doc-title').fill('Wiersze notatek');peer.get_by_label('Nazwa dokumentu 1',exact=True).fill('Notatki');peer.get_by_label('Format dokumentu 1',exact=True).select_option('text')
   peer.locator('#pg-doc-op').click();peer.get_by_label('Działanie dokumentu 1',exact=True).select_option('lines')
   peer.locator('#pg-doc-output').click();peer.get_by_label('Nazwa wyniku dokumentów 1',exact=True).fill('Wiersze');peer.get_by_label('Źródło wyniku dokumentów 1',exact=True).select_option('r1')
   plan=click(peer,'#pg-doc-manual','pilot070_program_manual');assert plan['status']=='advisory_only'
   peer_hist=snapshot(db);question(page,'A ten dokument?',old,400);assert snapshot(db)==peer_hist and not peer_hist['chat_media']
   with closing(sqlite3.connect(str(w/'private-localappdata/LocalAgentAI/private-agent070/program-pilot.sqlite'))) as c:
    phase,size=c.execute('SELECT phase,length(envelope) FROM key_state WHERE id=1').fetchone();assert phase=='enabled' and size>32
   click(peer,'#pg-discard','pilot070_program_discard');peer.close()
   checkpoint("native_dpapi_peer_held")
   # Exact same-window reset clears visible old attachment and backend token.
   page.close();page=load(browser,url,errors,external,trace);choose(page,selected['a'],trace);old=accept(page,read(page,cases['a'],trace))
   if not page.locator('#chat-clear').is_visible():page.locator('#tools-toggle').click()
   expect(page.locator('#chat-clear')).to_be_visible()
   page.once('dialog',lambda dialog:dialog.accept());click(page,'#chat-clear','chat_clear')
   if not page.locator('#chat-page').is_visible():page.locator('#tools-toggle').click()
   expect(page.locator('#chat-page')).to_be_visible();expect(page.locator('#docx076-result')).to_be_visible();expect(page.locator('#docx076-result')).to_be_empty()
   assert api(url,'docx076_question',{'token':old['token'],'question':'Po resecie?','confirmation':True})[0]==400
   checkpoint("reset_visible_and_stale")
   choose(page,selected['b'],trace);old=accept(page,read(page,cases['b'],trace));history=snapshot(db)
   page.close();ended,p=p,None;stop(ended,0);assert ended.poll()==0
   p,url=server(project,db);page=load(browser,url,errors,external,trace);assert snapshot(db)==history
   assert api(url,'docx076_question',{'token':old['token'],'question':'Po restarcie?','confirmation':True})[0]==400
   assert api(url,'docx076_status',{})[0]==200
   choose(page,selected['b'],trace);fresh=accept(page,read(page,cases['b'],trace));assert fresh['receipt']==old['receipt'];click(page,'#docx076-discard','docx076_discard')
   checkpoint("restart_exact")
   assert snapshot(db)==history and not history['chat_media'] and not history['chat_anchors'] and all('Kontrola dostawy' not in str(v) for v in history.values())
   assert sha(path.read_bytes())==cases['b']['sha256'] and before=={k:sha(f.read_bytes()) for k,f in selected.items()} and list(project.iterdir())==[path]
   assert not errors and not external,(len(errors),len(external))
   page.close();ended,p=p,None;stop(ended,0);assert ended.poll()==0
   transfers=[r for r in trace if r['route']=='docx076_attach_bytes']
   assert len(transfers)==8 and all(r['sha256']==r['declared_sha'] and r['origin']=='127.0.0.1' for r in transfers)
   proof={'actual_chromium':browser.version,'browser_distribution':'installed_system_Google_Chrome','browser_exe_sha256':expected_sha,'native_dpapi_peer':True,'actual_filechooser_event':True,'physical_os_dialog_human':False,'cancel_no_bytes':True,'metadata_only_offer':True,'binary_transfers':transfers,'same_name_distinct_sha':True,'historical_question_no_model_answer':True,'draft_preserved':True,'project_ntfs_prior_exact':True,'stale_peer_reset_restart_held':True,'source_unchanged':True,'history_unchanged_for_docx':True,'no_docx_persistence':True,'model_calls':0,'external_page_requests':0,'page_errors':0,'owned_child_reaped':True}
  finally:
   if p is not None:stop(p,expected=None)
   browser.close();assert sha(exe.read_bytes())==expected_sha
 assert not Path(td).exists(),'fixture temp remains'
 print(json.dumps({**proof,'fixture_temp_absent':True},ensure_ascii=False,sort_keys=True))
 print('PASS actual installed Windows Chromium DOCX file chooser, exact bounded local bytes, historical receipt and owner isolation; no inference or persistence.')
if __name__=='__main__':main()
