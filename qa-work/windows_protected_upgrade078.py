"""Inert synthetic native Windows direct 77->78, actual DPAPI only."""
import os,sys,sqlite3,tempfile,json,hashlib
from pathlib import Path
from contextlib import closing
from test_native_methods_windows070 import seed,server,bankrow,wav
from test_native_methods_http070 import prepare,run
from test_gui_browser070 import api,stop

def snap(db,private):
    with closing(sqlite3.connect(db)) as c:
        rows=c.execute("SELECT name,value FROM chat_options WHERE name IN ('local_goal_pilot_active070_HOLD','local_goal_pilot_opt_in070') OR name GLOB 'local_goal_pilot070_*' ORDER BY name").fetchall()
    assert len(rows)==3 and dict(rows)['local_goal_pilot_opt_in070']=='enabled'
    assert bankrow(db) is None
    keys=[]
    for name in ('read-pilot.sqlite','experience.sqlite'):
        with closing(sqlite3.connect(private/name)) as c:
            phase,blob=c.execute('SELECT phase,envelope FROM key_state WHERE id=1').fetchone()
            assert phase=='enabled' and isinstance(blob,bytes)
            keys.append(hashlib.sha256(blob).hexdigest())
    assert keys[0]!=keys[1]
    bank=bankrow(private/'experience.sqlite')[0]
    return rows,keys,bank

def main():
    assert sys.platform=='win32' and os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
    assert not os.getenv('BOB_METHOD_QA_LINUX')
    old,new=(Path(x).resolve(strict=True) for x in sys.argv[1:])
    assert old!=new
    one=('Glos.wav','Widok.png','Rejestr.csv');two=('Echo.wav','Kadr.png','Wiersze.csv')
    with tempfile.TemporaryDirectory() as td:
        w=Path(td).resolve(strict=True);root=w/'project';root.mkdir();app=w/'app';app.mkdir();orig=seed(root);db=w/'chat.sqlite'
        private=app/'LocalAgentAI'/'private-agent070'
        # Exact source and executable selected independently by reviewed workflow.
        def start(source,project=root,database=db,private_app=app):
            # Existing exact production child opens actual DPAPI. Synthetic
            # profile variables scoped only while spawning the owned child,
            # never retained in Chromium/browser parent environment.
            keys={'PYTHONPATH':os.pathsep.join((str(source/'bob-python'),str(source/'qa-work'))),
                  'HOME':str(private_app),'USERPROFILE':str(private_app),'PYTHONDONTWRITEBYTECODE':'1'}
            saved={k:os.environ.get(k) for k in keys};old_cwd=Path.cwd()
            try:
                os.environ.update(keys);os.chdir(project.parent)
                return server(project,database,private_app,None,False)
            finally:
                os.chdir(old_cwd)
                for k,v in saved.items():
                    if v is None:os.environ.pop(k,None)
                    else:os.environ[k]=v
        p,url=start(old)
        try:
            assert api(url,'pilot070_read_status',{})==(200,{'enabled':False,'retained':False})
            assert api(url,'experience070_status',{})==(200,{'state':'disabled'})
            assert api(url,'pilot070_read_enable',{'confirmation':True})==(200,{'enabled':True})
            r=run(url,prepare(url,one));assert 'Warunki: 3 spełnionych, 0 niespełnionych.' in r['answer']
            assert api(url,'experience070_enable',{'confirmation':True})==(200,{'enabled':True,'state':'enabled'})
            code,m=api(url,'experience070_offer',{});assert code==200 and m['state']=='confirm'
            code,x=api(url,'experience070_learn',{'challenge':m['challenge'],'confirmation':True})
            assert code==200 and x['receipt_id'];rid=x['receipt_id']
            before=snap(db,private);assert all(n not in before[2] for n in orig)
        finally:stop(p)
        p,url=start(new)
        try:
            assert api(url,'pilot070_read_status',{})==(200,{'enabled':True,'retained':True})
            code,r2=api(url,'pilot070_read_progress',{});assert code==200
            assert r2=={k:r[k] for k in r2} and r2['status']=='verified' and r2['verified_count']==6
            assert api(url,'experience070_status',{})==(200,{'state':'enabled'})
            code,m=api(url,'experience070_list',{});assert code==200 and any(x['id']==rid and x['status']=='active' for x in m['rows'])
            assert snap(db,private)==before
            second=prepare(url,two)
            code,m=api(url,'experience070_suggest',{});assert code==200 and m['state']=='advisory_only' and m['receipt_id']==rid
            assert bankrow(private/'experience.sqlite')[0]==before[2]
            orig['Echo.wav']=wav(22050,2);(root/'Echo.wav').write_bytes(orig['Echo.wav'])
            r3=run(url,second);assert '22050 Hz' in r3['answer'] and 'Warunki: 1 spełnionych, 2 niespełnionych.' in r3['answer']
            assert {f.name:f.read_bytes() for f in root.iterdir()}==orig
            assert snap(db,private)[1:]==before[1:] # no key regeneration or automatic teach
        finally:stop(p)
        # New health mode uses the migrated, actually protected same-account key.
        # The seeded old comparison has no health receipt. Keep old comparison chat as historical.
        from playwright.sync_api import sync_playwright,expect
        from goal_contract068 import digest
        active='local_goal_pilot_active070_HOLD'
        def signed_history():
            with closing(sqlite3.connect(db)) as con:
                opts=dict(con.execute("SELECT name,value FROM chat_options WHERE name=? OR name GLOB ?",(active,'local_goal_pilot070_*')))
                h=con.execute("SELECT id,role,content FROM chat_messages ORDER BY id").fetchall()
                a=con.execute("SELECT * FROM chat_anchors ORDER BY 1").fetchall()
            scope=json.loads(opts[active]);receipt=json.loads(opts['local_goal_pilot070_'+scope['payload']['session']])
            assert set(scope)==set(receipt)=={'format','payload','mac'}
            assert len(scope['mac'])==len(receipt['mac'])==64
            return scope['payload'],receipt['payload'],h,a
        old_legacy=signed_history()
        # Review now has a separately authenticated unapproved ACTIVE record;
        # prior historical run bytes must remain intact until selection.
        with closing(sqlite3.connect(db)) as con:
            legacy_key='local_goal_pilot070_'+old_legacy[0]['session']
            legacy_raw=con.execute('SELECT value FROM chat_options WHERE name=?',(legacy_key,)).fetchone()[0]
        def review_history():
            with closing(sqlite3.connect(db)) as con:
                opts=dict(con.execute("SELECT name,value FROM chat_options WHERE name=? OR name GLOB ?",(active,'local_goal_pilot070_*')))
                h=con.execute("SELECT id,role,content FROM chat_messages ORDER BY id").fetchall()
                a=con.execute("SELECT * FROM chat_anchors ORDER BY 1").fetchall()
            scope=json.loads(opts[active])
            assert set(scope)=={'format','payload','mac'} and len(scope['mac'])==64
            review=scope['payload']
            assert review['phase']=='review' and review['session']!=old_legacy[0]['session']
            assert 'local_goal_pilot070_'+review['session'] not in opts and opts[legacy_key]==legacy_raw
            return review,json.loads(opts[legacy_key])['payload'],h,a
        valid=orig['Widok.png'];(root/'Widok.png').write_bytes(b'bad PNG')
        q='Sprawdź poprawność plików Widok.png, Glos.wav i Rejestr.csv.'
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True)
            def page_for(url):
                page=browser.new_page();errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('dialog',lambda d:d.accept())
                page.goto(url);page.locator('#pilot070-read summary').click()
                return page,errors
            p,url=start(new)
            try:
                page,errors=page_for(url)
                page.locator('#pilot070-goal').fill(q);page.locator('#pilot074-health').click()
                page.locator('#pilot070-select').wait_for()
                # Windows review creates the new user turn and revokes the old
                # active scope (without dispatch). Preserve exact old evidence.
                reviewed=review_history()
                status,review_status=api(url,'pilot070_read_progress',{})
                assert status==200 and review_status=={'status':'review_available','source_read':False}
                assert reviewed[0]['phase']=='review' and reviewed[0]['project']==old_legacy[0]['project']
                assert reviewed[1]==old_legacy[1]
                assert reviewed[2][:-1]==old_legacy[2] and reviewed[2][-1][1:]==('user',q)
                assert reviewed[3]==old_legacy[3]
                expect(page.locator('#pilot070-status')).to_contain_text('Jeszcze niczego nie odczytałem')
                assert snap(db,private)[1:]==before[1:]
                page.locator('#pilot070-select').click()
                expect(page.locator('#pilot074-pending')).to_be_visible(timeout=20000)
                expect(page.locator('#pilot070-status')).to_contain_text('Jeszcze nie zapisano')
                pending=signed_history()
                a,r,h,anchors=pending
                assert a['binding_mode']=='exact_health074' and 'health_final_sha074' not in a
                assert r['phase']=='done' and [x['status'] for x in r['steps']].count('verified')==2
                assert h[:-1]==old_legacy[2] and h[-1][1:]==('user',q) and anchors==old_legacy[3]
                assert h==reviewed[2] and anchors==reviewed[3] and a['session']!=old_legacy[0]['session']
                with closing(sqlite3.connect(db)) as con:
                    assert con.execute("SELECT 1 FROM chat_options WHERE name=?",('local_goal_pilot070_'+old_legacy[0]['session'],)).fetchone() is None
                assert snap(db,private)[1:]==before[1:] and not errors
                page.close()
            finally:stop(p)
            (root/'Widok.png').write_bytes(valid)
            p,url=start(new)
            try:
                page,errors=page_for(url)
                expect(page.locator('#pilot074-pending')).to_be_visible(timeout=20000)
                assert signed_history()==pending and snap(db,private)[1:]==before[1:]
                page.locator('#pilot074-failed').select_option('s1')
                page.locator('#pilot074-retry').click();page.locator('#pilot074-confirm').wait_for()
                page.locator('#pilot074-confirm').click()
                expect(page.locator('#pilot070-status')).to_contain_text('Wynik zapisany',timeout=20000)
                final=signed_history();af,rf,hf,aa=final
                assert af['health_final_sha074']==digest(rf) and rf['steps'][1:]==r['steps'][1:]
                assert rf['steps'][0]['attempts']==r['steps'][0]['attempts']+1
                assert all(x['status']=='verified' for x in rf['steps']) and hf[:-1]==h and len(aa)==len(anchors)+1
                assert 'historyczne' in hf[-1][2] and snap(db,private)[1:]==before[1:]
                page.locator('#pilot070-resume').click()
                expect(page.locator('#pilot070-status')).to_contain_text('Wynik zapisany')
                assert signed_history()==final and not errors
                page.close()
            finally:stop(p);browser.close()
        assert {f.name:f.read_bytes() for f in root.iterdir()}==orig
        print('PASS migrated native Windows protected key + bank: real Chromium pending restart, failed receipt replaced once, previous observation rows unchanged, one final marker and immutable replay',flush=True)
        print('PASS native Windows DPAPI direct 77->78: retained signed old receipt, active method, unchanged envelopes and bank, advisory fresh read after update')
        # Actual old 0.77 signed unapproved review, separate synthetic DB;
        # current product must retain it without granting reads or reviving token.
        # The old 0.76 orphan negative remains in final review regression.
        import test_native_methods_windows070 as native_fixture
        from test_gui_http070 import stream
        orphan=w/'orphan';orphan.mkdir();project=orphan/'project';project.mkdir();orphan_app=orphan/'app';orphan_app.mkdir()
        original=seed(project);orphan_db=orphan/'chat.sqlite';trace=orphan/'source-captures.jsonl'
        original_child=native_fixture.CHILD
        entry='gui.serve(st,no_browser=True)'
        assert original_child.count(entry)==1
        capture_code=r'''
import snapshot_windows070,json
actual_snapshot=snapshot_windows070.permitted
def observe(root,rel,*a,**kw):
 with (Path(sys.argv[1]).parent/'source-captures.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(rel)+'\n')
 return actual_snapshot(root,rel,*a,**kw)
snapshot_windows070.permitted=observe
gui.serve(st,no_browser=True)
'''
        native_fixture.CHILD=original_child.replace(entry,capture_code)
        def orphan_state():
            with closing(sqlite3.connect(orphan_db)) as con:
                h=con.execute('SELECT id,role,content FROM chat_messages ORDER BY id').fetchall()
                opts=dict(con.execute("SELECT name,value FROM chat_options WHERE name=? OR name GLOB 'local_goal_pilot070_*' OR name='local_goal_pilot_opt_in070'",(active,)))
                anchors=con.execute('SELECT * FROM chat_anchors ORDER BY 1').fetchall()
            return h,opts,anchors
        def captures():return list(map(json.loads,trace.read_text().splitlines())) if trace.exists() else []
        def envelope():
            with closing(sqlite3.connect(orphan_app/'LocalAgentAI'/'private-agent070'/'read-pilot.sqlite')) as con:
                phase,raw=con.execute('SELECT phase,envelope FROM key_state WHERE id=1').fetchone()
                assert phase=='enabled' and isinstance(raw,bytes) and len(raw)>32
            return hashlib.sha256(raw).hexdigest()
        try:
            p,url=start(old,project,orphan_db,orphan_app)
            try:
                assert api(url,'pilot070_read_enable',{'confirmation':True})==(200,{'enabled':True})
                legacy=prepare(url,one);old_orphan=orphan_state();key_hash=envelope()
                assert len(old_orphan[0])==1 and old_orphan[0][0][1]=='user' and not old_orphan[2] and captures()==[]
                assert set(old_orphan[1])=={'local_goal_pilot_opt_in070',active}
                assert old_orphan[1]['local_goal_pilot_opt_in070']=='enabled'
                signed_review=json.loads(old_orphan[1][active])
                assert set(signed_review)=={'format','payload','mac'} and len(signed_review['mac'])==64
                assert signed_review['payload']['phase']=='review' and signed_review['payload']['selected']==list(one)
                assert api(url,'pilot070_read_progress',{})==(200,{'status':'review_available','source_read':False})
            finally:stop(p)
            p,url=start(new,project,orphan_db,orphan_app)
            try:
                assert api(url,'pilot070_read_status',{})==(200,{'enabled':True,'retained':True})
                assert api(url,'pilot070_read_progress',{})==(200,{'status':'review_available','source_read':False})
                assert api(url,'pilot077_review_recover',{'confirmation':True},False)[0]==403
                assert api(url,'pilot077_review_recover',{'confirmation':False})[0]==400
                assert stream(url,{'op':'select','token':legacy['token'],'confirmation':True})[-1]=={'error':'no current host selection'}
                assert orphan_state()==old_orphan and envelope()==key_hash and captures()==[]
                code,fresh=api(url,'pilot077_review_recover',{'confirmation':True})
                assert code==200 and fresh['source_read'] is False and fresh['token']!=legacy['token'] and fresh['preview']==legacy['preview']
                assert orphan_state()==old_orphan and envelope()==key_hash and captures()==[]
                h,opts,anchors=orphan_state()
                assert h==old_orphan[0] and not anchors and opts==old_orphan[1] and json.loads(opts[active])['payload']['phase']=='review'
                result=run(url,fresh);assert 'Warunki: 3 spełnionych, 0 niespełnionych.' in result['answer']
                final_h,_,final_a=orphan_state()
                assert final_h[:-1]==h and len(final_a)==1 and envelope()==key_hash
                exact_captures=['Glos.wav','Glos.wav','Widok.png','Widok.png','Rejestr.csv','Rejestr.csv']
                assert captures()==exact_captures
                final_state=orphan_state()
                assert stream(url,{'op':'select','token':fresh['token'],'confirmation':True})[-1]=={'error':'no current host selection'}
                replay=stream(url,{'op':'resume','confirmation':True})[-1]['result']
                assert replay['status']=='verified' and replay['receipt_sha']==result['receipt_sha'] and orphan_state()==final_state and captures()==exact_captures and envelope()==key_hash
                assert {f.name:f.read_bytes() for f in project.iterdir()}==original
            finally:stop(p)
        finally:native_fixture.CHILD=original_child
        print('PASS actual old 0.77 authenticated review migration: same signed pending scope and DPAPI envelope, old token held, zero captures before explicit recovery and approval, exact single answer and source captures',flush=True)
if __name__=='__main__':main()
