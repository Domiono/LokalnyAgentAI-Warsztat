"""Actual Windows native DPAPI + Chromium UI; synthetic advisory, no inference."""
import sys,os,tempfile,json,sqlite3,copy,hashlib
from contextlib import closing
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from host import server,stop,api,intercept_local,cases
import program_backend071 as backend
import goal_contract068 as contract
def table(db,t):
 with closing(sqlite3.connect(str(db),timeout=10)) as c:return c.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall()
def history(db):return table(db,'chat_messages')
def media(db):return table(db,'chat_media')
def result(res,status=200):
 assert res.status==status,(res.status,res.url);return res.json()
def response(name):return lambda r:r.request.method=='POST' and r.url.endswith('/api/'+name)
def click(page,selector,route):
 with page.expect_response(response(route),timeout=30000) as ready:page.locator(selector).click()
 return result(ready.value)
def send(page,text,answer):
 page.locator('#chat-input').fill(text)
 # existing streamed chat result, no API bypass. Wait exact answer in latest
 # rendered assistant and ready send control; do not assume immediate response.
 page.locator('#chat-send').click()
 expect(page.locator('#chat-history')).to_contain_text(answer,timeout=30000)
 expect(page.locator('#chat-send')).to_be_enabled(timeout=30000)
def load(browser,url,errors,external):
 page=browser.new_page(accept_downloads=True);intercept_local(page,url,external);page.on('pageerror',lambda e:errors.append(str(e)))
 with page.expect_response(response('chat_history'),timeout=30000) as r:page.goto(url,wait_until='domcontentloaded')
 assert r.value.status==200
 return page
def panel(page,goal):
 # User writes ordinary natural goal in composer, then explicitly selects
 # existing program review panel. This is not automatic NL dispatch.
 page.locator('#chat-input').fill(goal)
 info=click(page,'#pg070 > summary','pilot070_program_status')
 assert info['enabled']
 # Existing panel takes composer draft only if current goal blank. For later
 # intentional separate task explicitly replace previous objective field.
 page.locator('#pg-goal').fill(goal)
 out=click(page,'#pg-prepare','pilot070_program_prepare');assert out['status']=='advisory_only'
 expect(page.locator('#pg-revise')).to_be_visible();expect(page.locator('#pg-select')).to_be_visible()
 return out
def start_revision(page,correction):
 page.locator('#pg-revise').click();expect(page.locator('#pg-select')).to_be_hidden()
 page.locator('#pg-revision-text').fill(correction)
 info=click(page,'#pg-revision-begin','pilot076_revision_begin');assert info['status']=='choose_fields'
 expect(page.locator('#pg-revision-root')).to_contain_text(info['original_goal'])
 return info
def review(page):
 return click(page,'#pg-revision-review','pilot076_revision_review')
def commit(page):
 out=click(page,'#pg-revision-commit','pilot076_revision_commit');assert out['status']=='advisory_only' and out['source_created'] is False
 expect(page.locator('#pg-revision')).to_be_hidden();expect(page.locator('#pg-select')).to_be_visible()
 return out
def main():
 assert '--native-dpapi' in sys.argv and sys.platform=='win32'
 fixture_root=os.environ.get('BOB_REVISION076_FIXTURE_ROOT');assert fixture_root and Path(fixture_root).resolve(strict=True).is_dir(),'owned fixture root missing'
 # Playwright/Chrome disposable profile and child temporary files under this same owned parent.
 for k in ('TEMP','TMP','TMPDIR'):os.environ[k]=fixture_root
 with tempfile.TemporaryDirectory(dir=fixture_root) as td,sync_playwright() as pw:
  w=Path(td).resolve(strict=True);project=w/'project';project.mkdir();(project/'original.txt').write_bytes(b'unchanged');db=w/'memory.db';key=os.urandom(32)
  opt={'headless':True,'args':['--disable-background-networking','--disable-component-update','--no-first-run','--disable-default-apps','--disable-sync','--no-default-browser-check']}
  # Host preflight selected only installed machine Chrome; never ask
  # Playwright to fetch or use its bundled chromium executable.
  supplied=os.environ.get('BOB_REVISION076_BROWSER_EXE','')
  expected_sha=os.environ.get('BOB_REVISION076_BROWSER_SHA256','')
  assert supplied and len(expected_sha)==64 and all(c in '0123456789abcdef' for c in expected_sha),'missing installed browser proof'
  executable=Path(supplied).resolve(strict=True)
  allowed={str((Path(os.environ[k])/'Google'/'Chrome'/'Application'/'chrome.exe').resolve()).casefold() for k in ('ProgramFiles','ProgramFiles(x86)','ProgramW6432') if os.environ.get(k)}
  assert str(executable).casefold() in allowed and executable.is_file() and not executable.is_symlink(),'unexpected system Chrome executable'
  assert hashlib.sha256(executable.read_bytes()).hexdigest()==expected_sha,'system Chrome SHA changed before launch'
  opt['executable_path']=str(executable)
  browser=pw.chromium.launch(**opt);version=browser.version
  errors=[];external=[];p=None
  try:
   assert version==os.environ.get('BOB_REVISION076_BROWSER_VERSION'),'installed Chrome version mismatch'
   p,url=server(project,db,key,True);assert api(url,'pilot070_program_status',{},False)[0]==403
   page=load(browser,url,errors,external)
   send(page,cases['first_chat'],cases['first_answer']);rows=history(db);assert rows[-2][2]==cases['first_chat'] and cases['first_answer'] in rows[-1][2]
   page.locator('#chat-input').fill(cases['goal'])
   info=click(page,'#pg070 > summary','pilot070_program_status');assert info=={'enabled':False,'saved':[]}
   info=click(page,'#pg-enable','pilot070_program_enable');assert info=={'enabled':True,'saved':[]}
   expect(page.locator('#pg-goal')).to_have_value(cases['goal'])
   p1=click(page,'#pg-prepare','pilot070_program_prepare');assert p1['status']=='advisory_only' and p1['graph_sha']==contract.digest(cases['graph'])
   before=history(db);assert not media(db)
   page.locator('#turn-ceiling071').select_option('local_only')
   v=start_revision(page,cases['first_correction']);assert v['original_goal']==cases['goal']
   field=page.get_by_label('Pole liczbowe 1 · Liczba etykiet · Maksimum',exact=True)
   expect(field).to_have_value('600');field.fill(cases['intermediate'])
   r1=review(page);assert r1['status']=='review';expect(page.locator('#pg-revision-preview')).to_contain_text('600 → 800')
   field.fill(cases['final_max']);expect(page.locator('#pg-revision-commit')).to_be_hidden();assert history(db)==before and not media(db)
   r2=review(page);assert r2['review_sha']!=r1['review_sha'];expect(page.locator('#pg-revision-preview')).to_contain_text('600 → 840')
   p2=commit(page);g2=copy.deepcopy(cases['graph']);g2['nodes'][0]['max']=cases['final_max']
   assert p2['graph_sha']==contract.digest(g2);expect(page.locator('#pg-preview')).to_contain_text('840')
   before2=history(db);assert before2[:-2]==before and before2[-1][2]==cases['first_correction'] and not media(db)
   assert api(url,'pilot070_program_select',{'token':p1['token'],'graph_sha':p1['graph_sha'],'confirmation':True})[0]==400
   # Next natural correction carries original goal, review cancel preserves
   # exact current graph and history, then repeat with explicit approval.
   v2=start_revision(page,cases['second_correction']);assert v2['original_goal']==cases['goal'] and v2['prior_corrections']==[cases['first_correction']]
   label=page.get_by_label('Wynik 1 · Koszt · Nazwa',exact=True);expect(label).to_have_value('Koszt');label.fill(cases['final_output']);r3=review(page);expect(page.locator('#pg-revision-preview')).to_contain_text('Koszt → Suma etykiet')
   canceled=click(page,'#pg-revision-cancel','pilot076_revision_cancel');assert canceled['status']=='cancelled';expect(page.locator('#pg-select')).to_be_visible();assert history(db)==before2 and not media(db)
   v3=start_revision(page,cases['second_correction']);assert v3['original_goal']==cases['goal']
   page.get_by_label('Wynik 1 · Koszt · Nazwa',exact=True).fill(cases['final_output']);review(page);p3=commit(page)
   final=copy.deepcopy(g2);final['outputs'][0]['label']=cases['final_output'];assert p3['graph_sha']==contract.digest(final)
   before3=history(db);assert before3[:-2]==before2 and before3[-1][2]==cases['second_correction'] and not media(db)
   # Existing distinct user approvals; before Keep source is in memory only.
   prepared=click(page,'#pg-select','pilot070_program_select');assert prepared['status']=='awaiting_approval' and prepared['saved'] is False and prepared['steps'][-1]['status']=='awaiting_approval'
   assert history(db)==before3 and not media(db);expect(page.locator('#pg-keep')).to_be_visible()
   kept=click(page,'#pg-keep','pilot070_program_keep');assert kept['status']=='source_ready' and kept['anchor']['build_state']=='source_ready' and kept['executed'] is False
   mid=kept['id'];code,raw=api(url,'pilot070_program_download',{'id':mid});assert code==200
   assert backend.source_goal(raw)==final and backend.valid_archive(raw,kept['anchor'])
   assert len(media(db))==1 and api(url,'chat_archive',{'id':mid})[0]!=200 and api(url,'pilot070_program_build',{'id':mid,'confirmation':False})[0]!=200
   # Fresh peer owner, explicit scope changed after review -> same graph,
   # old UI commit hidden until fresh begin. Other browser accepted turn then
   # invalidates pending owner and stale review exact independently.
   page.locator('#pg-goal').fill(cases['peer_goal']);p4=click(page,'#pg-prepare','pilot070_program_prepare');assert p4['graph_sha']==contract.digest(cases['peer_graph'])
   page.locator('#turn-ceiling071').select_option('local_only');v4=start_revision(page,cases['peer_correction'])
   field4=page.get_by_label('Pole liczbowe 1 · Liczba paczek · Maksimum',exact=True);field4.fill(cases['peer_max']);rev4=review(page)
   basehist=history(db);page.locator('#turn-ceiling071').select_option('legacy')
   expect(page.locator('#pg-revision-commit')).to_be_hidden();expect(page.locator('#pg-revision-review')).to_be_hidden();assert history(db)==basehist and len(media(db))==1
   page.locator('#turn-ceiling071').select_option('local_only');fresh=click(page,'#pg-revision-begin','pilot076_revision_begin')
   field4=page.get_by_label('Pole liczbowe 1 · Liczba paczek · Maksimum',exact=True);field4.fill(cases['peer_max'])
   r4=review(page);assert r4['status']=='review'
   peer=load(browser,url,errors,external);send(peer,cases['new_chat'],cases['new_answer']);peer.close()
   old=history(db);assert old[-2][2]==cases['new_chat'] and cases['new_answer'] in old[-1][2];assert len(media(db))==1
   # Actual browser stale click is rejected by backend, not merely hidden.
   with page.expect_response(response('pilot076_revision_commit'),timeout=30000) as bad:page.locator('#pg-revision-commit').click()
   assert bad.value.status==400;expect(page.locator('#pg-revision-status')).not_to_be_empty()
   assert history(db)==old and len(media(db))==1
   # Close tab and open new current Bob window, create pending review then
   # restart process; durable history and verified kept source remain exact,
   # pending volatile UI retired, no new archive.
   page.close();page=load(browser,url,errors,external)
   pending=panel(page,cases['peer_goal']);assert pending['status']=='advisory_only'
   vv=start_revision(page,cases['peer_correction']);page.get_by_label('Pole liczbowe 1 · Liczba paczek · Maksimum',exact=True).fill(cases['peer_max']);review(page)
   oldhistory=history(db);assert len(media(db))==1
   page.close();ended,p=p,None;stop(ended,expected=3);assert ended.poll()==0
   p,url=server(project,db,key,True);page=load(browser,url,errors,external)
   current=click(page,'#pg070 > summary','pilot070_program_status');assert current['enabled'] and current['saved']==[mid]
   expect(page.locator('#pg-revise')).to_be_hidden();expect(page.locator('#pg-select')).to_be_hidden();expect(page.locator('#pg070')).to_contain_text('Po ponownym uruchomieniu programu przygotuj plan od nowa.')
   assert history(db)==oldhistory and api(url,'pilot070_program_download',{'id':mid})==(200,raw) and len(media(db))==1
   assert not errors and not external,(len(errors),len(external))
   assert (project/'original.txt').read_bytes()==b'unchanged'
   page.close();ended,p=p,None;stop(ended,expected=0);assert ended.poll()==0
   proof={'actual_chromium':version,'browser_distribution':'installed_system_Google_Chrome','browser_exe_sha256':expected_sha,'native_dpapi':True,'fixture_reply_count':3,'real_inference':False,'source_sha':hashlib.sha256(raw).hexdigest(),'source_bytes':len(raw),'source_kind':kept['anchor']['kind'],'exact_graph_sha':contract.digest(final),'separate_source_approval':True,'separate_keep_approval':True,'before_keep_media':0,'after_keep_media':1,'stale_field_rereview':True,'cancel_preserved_plan':True,'scope_change_requires_begin':True,'peer_accepted_stale_held':True,'restart_history_exact':True,'restart_archive_exact':True,'volatile_pending_retired':True,'project_unchanged':True,'external_requests':0,'page_errors':0,'no_execution':True,'owned_child_reaped':True}
  finally:
   if p is not None:stop(p,expected=None)
   browser.close()
   assert hashlib.sha256(executable.read_bytes()).hexdigest()==expected_sha,'system Chrome executable changed during QA'
 assert not Path(td).exists(),'fixture temp remains after cleanup'
 print(json.dumps({**proof,'fixture_temp_absent':True},ensure_ascii=False,sort_keys=True))
 print('PASS actual Windows Chromium native DPAPI pending program revision, exact source-only receipt after explicit prepare/keep and restart; no inference or execution.')
if __name__=='__main__':main()
