"""Actual Windows native NTFS handle + authenticated Chromium DOM, synthetic-only."""
import contextlib,json,os,pathlib,sqlite3,subprocess,sys,tempfile,urllib.request,urllib.error,hashlib
from playwright.sync_api import sync_playwright,expect
from fresh_menu_fixture import *
OUT=pathlib.Path(os.environ["BOB_MENU_PROOF"]).resolve();OUT.mkdir(parents=True,exist_ok=True)
assert os.name=="nt","actual Windows only"
sha=lambda b:hashlib.sha256(b).hexdigest()
SCRIPT="""import gui,os,python_call_host072 as h,snapshot_windows070 as win
from pathlib import Path
proof=Path(os.environ['BOB_QA_PROOF'])
def note(v):
 with proof.open('a',encoding='utf8') as f:f.write(v+'\\n')
real=h.scan
def scan(*a,**kw):
 note('scan');return real(*a,**kw)
h.scan=scan
old=win.permitted
def permitted(*a,**kw):
 note('snapshot_read:'+str(a[1]));return old(*a,**kw)
win.permitted=permitted
gui.main()"""
@contextlib.contextmanager
def serve(root,files,tag):
    project=root/tag;project.mkdir()
    for k,v in files.items():(project/k).write_bytes(v.encode())
    db=root/(tag+".sqlite");events=root/(tag+"-reads.txt");stderr=root/(tag+".err")
    env={**os.environ,"HOME":str(root),"USERPROFILE":str(root),"BOB_QA_PROOF":str(events),"PYTHONDONTWRITEBYTECODE":"1"}
    with stderr.open("w+",encoding="utf-8") as err:
        proc=subprocess.Popen([sys.executable,"-c",SCRIPT,"--project",str(project),"--port","18081","--memory",str(db),"--no-browser","--photo-only"],stdout=subprocess.PIPE,stderr=err,text=True,encoding="utf8",env=env)
        try:
            url=proc.stdout.readline().strip().split("adres: ",1)[1]
            base,session_token=url.split("#",1)
            def post(name,body,auth=True,origin=None):
                headers={"Content-Type":"application/json"}
                if auth:headers["X-Agent-Token"]=session_token
                if origin is not None:headers["Origin"]=origin
                req=urllib.request.Request(base+"api/"+name,data=json.dumps(body).encode(),headers=headers)
                try:
                    with urllib.request.urlopen(req,timeout=10) as response:return response.status,json.loads(response.read())
                except urllib.error.HTTPError as ex:return ex.code,json.loads(ex.read())
            def reads():return events.read_text().splitlines() if events.exists() else []
            def preserve():return all((project/k).read_bytes()==v.encode() for k,v in files.items())
            yield url,post,reads,preserve,db
            assert post("close",{})[0]==200;proc.wait(timeout=10);assert proc.returncode==0
        finally:
            if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
            # Do not publish raw runner log/token; bounded proof only synthetic observations.
with tempfile.TemporaryDirectory() as td:
    root=pathlib.Path(td).resolve(strict=True)
    with serve(root,FILES,"project") as (url,post,reads,preserve,db):
        expect.set_options(timeout=60000)
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True)
            page=browser.new_page(viewport={"width":480,"height":920});page.goto(url)
            posts=[]
            def requested(req):
                if req.method!="POST":return
                name=req.url.rsplit("/",1)[-1]
                posts.append((name,req.post_data_json.get("choice") if name=="local_diagnostic_choose072" else None))
            page.on("request",requested)
            def send(q,n):
                page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
                expect(page.locator("#chat-history .bubble")).to_have_count(n)
                expect(page.locator("#chat-send")).to_be_enabled()
            def menu():
                with page.expect_response(lambda r:r.url.endswith("/api/chat_starters") and r.request.method=="POST") as response:
                    page.locator("#chat-starters > summary").click()
                assert response.value.status==200;v=response.value.json()["local_diagnostic_choice072"]
                card=page.locator("[data-local-tool072]");expect(card).to_be_visible();expect(card).to_contain_text("Narzędzie lokalne");expect(card).to_contain_text("Folder: project")
                assert not reads();return v["token"],card
            send(GOAL,2);assert not reads() and preserve()
            old,card=menu();page.screenshot(path=str(OUT/"menu-open.png"))
            card.get_by_role("button",name="Nie teraz",exact=True).click();expect(card).to_have_count(0);assert not reads()
            assert post("local_diagnostic_choose072",{"token":old,"choice":"inspect","confirmation":True})[0]==400
            old,card=menu()
            send("Co potrafisz?",4);assert not reads()
            tok,card=menu()
            old_payload={"token":old,"choice":"inspect","confirmation":True};assert post("local_diagnostic_choose072",old_payload)[0]==400
            payload={"token":tok,"choice":"inspect","confirmation":True}
            assert post("local_diagnostic_choose072",payload,False)[0]==403 and post("local_diagnostic_choose072",payload,True,"https://outside.invalid")[0]==403
            assert post("local_diagnostic_choose072",{**payload,"confirmation":False})[0]==400 and not reads()
            page.locator("#chat-input").fill("Niewysłany szkic")
            with page.expect_response(lambda r:r.url.endswith("/api/local_diagnostic_choose072") and r.request.method=="POST") as response:
                card.get_by_role("button",name="Sprawdź połączenia funkcji Python",exact=True).click()
            assert response.value.status==200
            last=page.locator("#chat-history .bubble").last
            for x in EXPECT:expect(last).to_contain_text(x)
            expect(last).to_contain_text("nie przyczynę całej awarii")
            expect(page.locator("#chat-input")).to_have_value("Niewysłany szkic")
            expect(card).to_have_count(0)
            assert page.get_by_role("button",name="Zapisz poprawkę",exact=True).count()==0
            exact=["scan"]+["snapshot_read:"+p for p in sorted(FILES)]*2
            assert reads()==exact,reads()
            assert post("local_diagnostic_choose072",payload)[0]==400 and reads()==exact
            with contextlib.closing(sqlite3.connect(db)) as conn:
                rows=conn.execute("SELECT id,role,content FROM chat_messages ORDER BY id").fetchall()
                assert len(rows)==6 and rows[0][2]==GOAL and rows[4][2].startswith("Sprawdź połączenia funkcji Python") and all(x in rows[5][2] for x in EXPECT)
                anchor=json.loads(conn.execute("SELECT detail FROM chat_anchors WHERE message_id=?",(rows[-1][0],)).fetchone()[0]);assert anchor["kind"]=="project_read"
            assert preserve()
            page.screenshot(path=str(OUT/"menu-result.png"))
            # Browser actually issued one inspect and one cancel; stale direct POSTs never dispatch.
            assert posts.count(("local_diagnostic_choose072","inspect"))==1 and posts.count(("local_diagnostic_choose072","cancel"))>=1
            proof={"reads":reads(),"answer":rows[-1][2],"anchor_kind":anchor["kind"],"roles":[r[1] for r in rows],"draft_unchanged":True,"original_sha":{k:sha(v.encode()) for k,v in FILES.items()},"zero_prechoice":True,"stale_owner_held":True,"replay_held":True}
            browser.close()
    with serve(root,OTHER,"other-project") as (url,post,reads,preserve,db):
        assert post("local_diagnostic_choose072",payload)[0]==400 and not reads() and preserve()
        proof["new_selected_project_old_token_held"]=True
    (OUT/"windows-menu-proof.json").write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding="utf8")
print("PASS actual Windows Chromium universal menu, no prereads, explicit choice exact four NTFS sources 4+4, stale owner/replay/new project held, draft and original bytes preserved")
