"""Actual existing authenticated GUI/HTTP explicit whole-project diagnosis. No new UI.
Root frozen independent fixtures unchanged. Windows-native default; --http-only
is local host harness preflight and explicitly not a browser/native claim.
"""
import argparse,contextlib,hashlib,http.client,ipaddress,json,os,queue,sqlite3,subprocess,sys,tempfile,threading,urllib.parse,time
from pathlib import Path
FIXTURE_SHA='263d6fb84cce561a7a2a0f2e09e7d59685cafc861d663b5363684f3022a604d5'
PROMPT='Zdiagnozuj cały projekt'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def child(args):
    root=args.project.resolve(strict=True);sys.path.insert(0,str(args.source.resolve(strict=True)/'bob-python'))
    # Audit-only guard, blocks external DNS/connect BEFORE a real connection.
    # Preserve genuine loopback and OS handle implementation. No fake result.
    def local(addr):
        if isinstance(addr,tuple):addr=addr[0]
        if addr in (None,'','localhost','127.0.0.1','::1'):return True
        try:return ipaddress.ip_address(addr).is_loopback
        except (ValueError,TypeError):return False
    def audit(event,values):
        addr=values[1] if event=='socket.connect' else values[0] if event in ('socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo') else None
        if event in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo') and not local(addr):
            with args.net_log.open('a',encoding='utf-8') as f:f.write('blocked external operation\n')
            raise PermissionError('synthetic QA network ceiling')
    sys.addaudithook(audit)
    import gui
    gui.public_status=lambda:False # QA-only network availability indication, not fabricated tool result.
    backend=__import__('snapshot_windows070' if os.name=='nt' else 'snapshot070')
    actual=backend.permitted;st=root.stat(follow_symlinks=False);expected=(st.st_dev,st.st_ino)
    def observe(selected,relative,*a,**kw):
        assert Path(selected)==root and kw.get('expected_root')==expected,'unexpected selected-root scope'
        raw,digest=actual(selected,relative,*a,**kw)
        assert SHA(raw)==digest
        with args.trace.open('a',encoding='utf-8') as f:f.write(json.dumps({'path':relative,'sha256':digest,'expected_root_bound':True,'backend':backend.__name__},sort_keys=True)+'\n')
        return raw,digest
    backend.permitted=observe
    # Exactly actual State and Handler, no PAGE mutation or eval/CSP change.
    s=gui.State(gui.Workspace(root),gui.Memory(str(args.database)),gui.PhotoOnlyModel(),False)
    gui.serve(s,True)

def api(url,route,data,auth=True,wrong_origin=False):
    u=urllib.parse.urlsplit(url);c=http.client.HTTPConnection(u.hostname,u.port,timeout=30);headers={'Content-Type':'application/json'}
    if auth:headers['X-Agent-Token']=u.fragment
    if wrong_origin:headers['Origin']='http://127.0.0.1:1'
    try:
        c.request('POST','/api/'+route,json.dumps(data,ensure_ascii=False).encode(),headers);r=c.getresponse();return r.status,r.read()
    finally:c.close()

def start(args,work,project):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1','HOME':str(work/'home'),'USERPROFILE':str(work/'home'),'LOCALAPPDATA':str(work/'home'),'APPDATA':str(work/'home')};(work/'home').mkdir()
    cmd=[sys.executable,'-u',str(Path(__file__).resolve()),'--child','--source',str(args.source),'--project',str(project),'--database',str(work/'db.sqlite'),'--trace',str(work/'trace.jsonl'),'--net-log',str(work/'network.txt')]
    proc=subprocess.Popen(cmd,cwd=work,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf-8',errors='replace')
    pipe=queue.Queue();threading.Thread(target=lambda:pipe.put(proc.stdout.readline()),daemon=True).start()
    try:
        line=pipe.get(timeout=30).strip();url=line.split()[-1];u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
        return proc,url
    except Exception:stop(proc);raise RuntimeError('Synthetic loopback startup failed (URL not logged).') from None

def stop(proc):
    if proc.poll() is None:
        proc.terminate()
        try:proc.wait(timeout=10)
        except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=10)
    proc.stdout.close();proc.stderr.close()

def history(db):
    with contextlib.closing(sqlite3.connect(db)) as c:
        rows=c.execute('SELECT id,role,content FROM chat_messages ORDER BY id').fetchall()
        if len(rows)==2:
            a=c.execute('SELECT detail FROM chat_anchors WHERE message_id=?',(rows[-1][0],)).fetchone();anchor=json.loads(a[0]) if a else None
        else:anchor=None
        return rows,anchor

def test(args):
    if not args.http_only:assert os.name=='nt', 'actual Windows native required; use --http-only for Linux QA preflight'
    assert args.map_sha and len(args.map_sha)==64 and all(c in '0123456789abcdef' for c in args.map_sha) and args.source_count is not None and args.source_count>0
    assert SHA(args.fixtures.read_bytes())==FIXTURE_SHA and SHA(args.map.read_bytes())==args.map_sha
    cases=json.loads(args.fixtures.read_bytes());m=json.loads(args.map.read_bytes());assert len(m)==args.source_count and all(SHA((args.source/n).read_bytes())==v for n,v in m.items());records=[]
    browser=None;pw=None;browser_version=None
    if not args.http_only:
        from playwright.sync_api import sync_playwright,expect
        pw=sync_playwright().start();browser=pw.chromium.launch(headless=True);browser_version=browser.version;assert isinstance(browser_version,str) and browser_version
    try:
        for case in cases:
            with tempfile.TemporaryDirectory(prefix='signature-win073-') as td:
                work=Path(td).resolve(strict=True);project=work/'selected';project.mkdir()
                for name,body in case['files'].items():f=project/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body.encode('utf-8'))
                original={n:SHA((project/n).read_bytes()) for n in case['files']};ctx=None;proc=None;url='';stage='startup';page=None
                try:
                    proc,url=start(args,work,project);stage='unauthenticated requests'
                    body={'text':PROMPT,'network_ceiling071':'local_only'}
                    assert api(url,'chat_stream',body,auth=False)[0]==403 and api(url,'chat_stream',body,wrong_origin=True)[0]==403
                    assert history(work/'db.sqlite')[0]==[] and not (work/'trace.jsonl').exists()
                    stage='actual explicit diagnosis';requests=[];external=[];errors=[];displayed=None
                    if args.http_only:
                        code,raw=api(url,'chat_stream',body);assert code==200
                        event=[x['result'] for x in map(json.loads,raw.splitlines()) if 'result' in x];assert len(event)==1 and event[0]['proposals']==[];answer=event[0]['answer'];requests=[body]
                    else:
                        ctx=browser.new_context(viewport={'width':1000,'height':820});u=urllib.parse.urlsplit(url)
                        def guard(route):
                            q=urllib.parse.urlsplit(route.request.url)
                            if (q.scheme,q.netloc)==(u.scheme,u.netloc) or q.scheme in ('data','blob'):route.continue_()
                            else:external.append(q.scheme);route.abort()
                        ctx.route('**/*',guard);page=ctx.new_page();page.on('pageerror',lambda e:errors.append(type(e).__name__))
                        def observe_request(r):
                            if r.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_stream':requests.append(r.post_data_json)
                        page.on('request',observe_request)
                        with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_history',timeout=60000) as initial:page.goto(url,wait_until='domcontentloaded')
                        assert initial.value.status==200 and type(initial.value.json().get('chat_epoch068')) is int
                        expect.set_options(timeout=60000)
                        # Wait for genuine authenticated history/snapshot to initialize.
                        field=page.locator('#chat-input');expect(field).to_be_visible();button=page.locator('#chat-send');expect(button).to_be_enabled()
                        hist=page.locator('#chat-history .bubble');before=hist.count();assert before==0
                        select=page.locator('#turn-ceiling071');select.select_option('local_only');expect(select).to_have_value('local_only')
                        field.fill(PROMPT);expect(field).to_have_value(PROMPT);button.click()
                        expect(hist).to_have_count(2);expect(hist.last).to_contain_text('Diagnoza projektu:');expect(button).to_be_enabled();expect(page.locator('#chat-local .proposal')).to_have_count(0)
                        displayed=hist.last.inner_text();answer=history(work/'db.sqlite')[0][-1][2]
                        assert answer.replace('\r','') in displayed.replace('\r','') or ' '.join(answer.split()) in ' '.join(displayed.split())
                        assert not external and not errors
                        if args.proof_dir:page.screenshot(path=str(args.proof_dir/('ui-'+case['id']+'.png')))
                    assert len(requests)==1 and requests[0]['text']==PROMPT and requests[0]['network_ceiling071']=='local_only'
                    stage='verify exact persisted turn, source and trace'
                    rows,anchor=history(work/'db.sqlite');assert len(rows)==2 and rows[0][1:] == ('user',PROMPT) and rows[1][1:]==('assistant',answer) and isinstance(anchor,dict) and anchor.get('kind')=='project_read' and anchor.get('project')==SHA(str(project).encode()), {'rows':rows,'anchor':anchor,'answer':answer}
                    assert 'Nie uruchomiłem projektu i nie zmieniłem plików' in answer and 'To statyczne konflikty z widoczną deklaracją' in answer,answer
                    for p,line,target,decl in case['expected']:assert f'{p}:{line} — Konflikt argumentów z deklaracją {target}:{decl}' in answer
                    assert answer.count('Konflikt argumentów z deklaracją')==len(case['expected']),answer
                    if case['id']=='instrument':assert 'sprawdzone 0' in answer and 'pliki poza zakresem 3' in answer
                    if case['id']=='defaults':assert 'sprawdzone 1' in answer
                    after={f.relative_to(project).as_posix():SHA(f.read_bytes()) for f in project.rglob('*') if f.is_file()};assert after==original,{'original':original,'after':after}
                    trace=[json.loads(line) for line in (work/'trace.jsonl').read_text(encoding='utf-8').splitlines()];assert len(trace)==2*len(original),trace
                    for n,d in original.items():assert sum(t=={'path':n,'sha256':d,'expected_root_bound':True,'backend':'snapshot_windows070' if os.name=='nt' else 'snapshot070'} for t in trace)==2,(n,trace)
                    assert not (work/'network.txt').exists(),'unexpected server network audit denial'
                    records.append({'case':case['id'],'expected_conflicts':case['expected'],'answer':answer,'exact_persisted_turn':True,'actual_ui':not args.http_only,'displayed_matches':displayed is not None,'authorized_post_count':len(requests),'unauth_wrong_origin_held':True,'source_hashes':original,'selected_project_anchor_exact':True,'originals_unchanged':True,'strict_reads':trace,'external_denied_count':0})
                    stage='close authenticated host';assert api(url,'close',{})[0]==200
                    proc.wait(timeout=20);assert proc.returncode==0
                except Exception as e:
                    if page is not None and args.proof_dir:
                        try:page.screenshot(path=str(args.proof_dir/('failure-'+case['id']+'.png')))
                        except Exception:pass
                    # Suppress local token and URL in bounded QA proof/error.
                    detail=str(e)
                    if url:
                        fragment=urllib.parse.urlsplit(url).fragment
                        detail=detail.replace(url,'[authenticated loopback]')
                        if fragment:detail=detail.replace(fragment,'[redacted]')
                    raise RuntimeError(case['id']+' / '+stage+' / '+type(e).__name__+': '+detail[:400]) from None
                finally:
                    if ctx:ctx.close()
                    if proc:stop(proc)
    finally:
        if browser:browser.close()
        if pw:pw.stop()
    # Separate synthetic privacy/fresh-turn case; no modification to the
    # independent root fixture or existing request grammar.
    with tempfile.TemporaryDirectory(prefix='signature-sensitive073-') as td:
        work=Path(td).resolve(strict=True);project=work/'selected';project.mkdir();(project/'a.py').write_bytes(b'def subtotal(x): return x\n');(project/'b.py').write_bytes(b'from a import subtotal\ny=subtotal(missing=2)\n');original={p.name:SHA(p.read_bytes()) for p in project.iterdir()};proc=None;url=''
        marker='QA_SYNTHETIC_731_NOT_REAL';q='Zdiagnozuj cały projekt, nie działa formularz, token test '+marker
        try:
            proc,url=start(args,work,project);body={'text':q,'network_ceiling071':'local_only'}
            assert api(url,'chat_stream',body,auth=False)[0]==403 and history(work/'db.sqlite')[0]==[]
            # Existing ingress refuses credential assignments before any read.
            # Do not bypass that guard to exercise history redaction.
            explicit={'text':'Zdiagnozuj cały projekt, nie działa formularz, token: '+marker,'network_ceiling071':'local_only'}
            code,raw=api(url,'chat_stream',explicit);assert code==200
            err=[x for x in map(json.loads,raw.splitlines())];assert err==[{'error':'Nie wklejaj tokenów ani kluczy do rozmowy.'}]
            assert history(work/'db.sqlite')[0]==[] and not (work/'trace.jsonl').exists()
            code,raw=api(url,'chat_stream',body);assert code==200
            replies=[x['result'] for x in map(json.loads,raw.splitlines()) if 'result' in x];assert len(replies)==1;reply=replies[0];answer=reply['answer']
            rows,anchor=history(work/'db.sqlite');assert len(rows)==2 and rows[0][1:]==('user','[Pominięto prywatny zakres]') and rows[1][1:]==('assistant',answer) and isinstance(anchor,dict) and anchor.get('kind')=='project_read' and anchor.get('project')==SHA(str(project).encode())
            assert marker not in json.dumps(reply,ensure_ascii=False) and marker not in json.dumps(rows,ensure_ascii=False) and marker not in json.dumps(anchor) and reply['proposals']==[]
            assert 'b.py:2 — Konflikt argumentów z deklaracją a.py:1' in answer and 'Nie uruchomiłem projektu i nie zmieniłem plików' in answer
            assert {p.name:SHA(p.read_bytes()) for p in project.iterdir()}==original and not (work/'network.txt').exists()
            for f in work.glob('db.sqlite*'):assert marker.encode() not in f.read_bytes()
            assert api(url,'close',{})[0]==200;proc.wait(timeout=20);assert proc.returncode==0
            sensitive={'exact_one_redacted_user_and_assistant':True,'explicit_credential_ingress_held_before_read':True,'raw_marker_absent':True,'existing_project_read':True,'originals_unchanged':True,'unauth_held':True,'source_hashes':original,'proposals':0}
        finally:
            if proc:stop(proc)
    assert all(SHA((args.source/n).read_bytes())==v for n,v in m.items());print(json.dumps({'status':'PASS_EXPLICIT_PROJECT_SIGNATURE_GRAPH','sensitive_history':sensitive,'actual_os':sys.platform,'native_windows':os.name=='nt' and not args.http_only,'actual_browser':not args.http_only,'browser_version':browser_version,'source_map_sha':args.map_sha,'source_paths':len(m),'fixture_sha':FIXTURE_SHA,'records':records,'model_used':False,'project_writes':False,'natural_autonomy_claim':False,'android_claim':False},ensure_ascii=False,indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--child',action='store_true');p.add_argument('--source',required=True,type=Path);p.add_argument('--map',type=Path);p.add_argument('--map-sha');p.add_argument('--source-count',type=int);p.add_argument('--fixtures',type=Path);p.add_argument('--project',type=Path);p.add_argument('--database',type=Path);p.add_argument('--trace',type=Path);p.add_argument('--net-log',type=Path);p.add_argument('--proof-dir',type=Path);p.add_argument('--http-only',action='store_true');args=p.parse_args();child(args) if args.child else test(args)
