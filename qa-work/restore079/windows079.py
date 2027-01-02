"""One real Windows Edge + authenticated loopback restore, disposable synthetic only."""
import argparse,contextlib,hashlib,http.client,ipaddress,json,os,queue,sqlite3,subprocess,sys,tempfile,threading,time,urllib.parse,zipfile
from pathlib import Path
PIN="16a60fd58dc3af1437acd28130f0b14e5bdeffb270ab2bebf2be5b40cdf7ff43"
FILES={"Sterowanie.py":b"def triple(x):\n    return x*3\n","notatki/Opis.md":"# Próba\nDane fikcyjne.\n".encode(),"Dane.csv":b"Nr;Wartosc\n1;17\n2;23\n"}
PACK="Spakuj Sterowanie.py, notatki/Opis.md i Dane.csv do ZIP"
DENIED=[]
def loopback(a):
 if isinstance(a,tuple):a=a[0]
 if a in (None,"","localhost","127.0.0.1","::1"):return True
 try:return ipaddress.ip_address(a).is_loopback
 except (TypeError,ValueError):return False
def audit(event,values):
 if event in ("socket.connect","socket.bind","socket.getaddrinfo","socket.gethostbyname","socket.gethostbyaddr","socket.getnameinfo"):
  a=values[1] if event in ("socket.connect","socket.bind") else values[0]
  if not loopback(a):DENIED.append(event);raise PermissionError("synthetic QA network ceiling")
sys.addaudithook(audit)
class NoModel:
 text_available=False
 def complete(self,*a,**k):raise AssertionError("Unexpected model")
def sha(b):return hashlib.sha256(b).hexdigest()
def inv(root):return {p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob("*") if p.is_file()}
def snapshot(db):
 if not db.exists():return {}
 with contextlib.closing(sqlite3.connect(db)) as c:
  return {t:c.execute(f"SELECT * FROM {t} ORDER BY rowid").fetchall() for t in ("chat_messages","chat_anchors","chat_media","chat_media_refs","chat_options")}
def child(a):
 import gui
 from agent import Workspace,Memory
 assert os.environ["BOB_DISPOSABLE_HISTORY"]=="1"
 gui.serve(gui.State(Workspace(a.project),Memory(str(a.db)),NoModel(),False),True)
 assert not DENIED
def main(a):
 assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
 if not a.http_only:
  assert os.name=="nt" and a.browser.is_file() and sha(a.browser.read_bytes())==PIN
 assert a.proof_dir.is_dir()
 out=a.proof_dir/"native-runtime";out.mkdir(exist_ok=True)
 phase="startup";external=[];page_errors=[];closed=[];calls=[];p=url=page=ctx=browser=pw=None
 with tempfile.TemporaryDirectory(prefix="restore079-") as td:
  d=Path(td).resolve(strict=True);src=d/"source";src.mkdir();dest=d/"destination";dest.mkdir();home=d/"home";home.mkdir();db=d/"memory.sqlite"
  for n,b in FILES.items():q=src/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
  env={**os.environ,"HOME":str(home),"USERPROFILE":str(home),"LOCALAPPDATA":str(home),"APPDATA":str(home),"PYTHONUTF8":"1","PYTHONDONTWRITEBYTECODE":"1"}
  def api(name,body=None,raw=None,headers=None):
   u=urllib.parse.urlsplit(url);origin=f"http://127.0.0.1:{u.port}"
   data=json.dumps(body or {},ensure_ascii=False).encode() if raw is None else raw
   h={"X-Agent-Token":u.fragment,"Origin":origin,"Content-Type":"application/json","Content-Length":str(len(data))};h.update(headers or {})
   c=http.client.HTTPConnection("127.0.0.1",u.port,timeout=25)
   try:c.request("POST","/api/"+name,data,h);r=c.getresponse();b=r.read();calls.append([name,r.status]);return r.status,b
   finally:c.close()
  def obj(name,body,status=200,**kw):
   code,raw=api(name,body,**kw);assert code==status,(name,code);return json.loads(raw)
  def start():
   nonlocal p,url,ctx,page
   assert p is None
   p=subprocess.Popen([sys.executable,"-u",str(Path(__file__).resolve()),"--child","--project",str(src),"--db",str(db)],cwd=str(d),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding="utf-8",errors="strict")
   q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start()
   line=q.get(timeout=40).strip();prefix="Otwórz ten prywatny lokalny adres: "
   assert line.startswith(prefix);url=line[len(prefix):];u=urllib.parse.urlsplit(url)
   assert u.scheme=="http" and u.hostname=="127.0.0.1" and u.port and u.fragment
   if browser:
    ctx=browser.new_context(viewport={"width":1000,"height":920},service_workers="block",accept_downloads=True)
    def route(request):
     target=urllib.parse.urlsplit(request.request.url)
     if target.scheme in ("http","https") and (target.hostname!="127.0.0.1" or target.port!=u.port):
      external.append(True);request.abort();return
     request.continue_()
    ctx.route("**/*",route);page=ctx.new_page();page.on("pageerror",lambda _:page_errors.append(True))
    with page.expect_response(lambda r:r.request.method=="POST" and urllib.parse.urlsplit(r.url).path=="/api/chat_history",timeout=60000) as initial:
     page.goto(url,wait_until="domcontentloaded")
    assert initial.value.status==200
  def close():
   nonlocal p,url,ctx,page
   if ctx:ctx.close();ctx=None;page=None
   assert p and p.poll() is None
   assert api("close",{})[0]==200;p.wait(timeout=20);assert p.returncode==0
   closed.append(p.pid);p.stdout.close();p.stderr.close();p=None;url=None
  def send(q,marker):
   if page:
    page.locator("#turn-ceiling071").select_option("local_only")
    editor=page.locator("#chat-input");editor.fill(q);assert editor.input_value()==q
    with page.expect_response(lambda r:r.request.method=="POST" and urllib.parse.urlsplit(r.url).path=="/api/chat_stream",timeout=60000) as e:
     page.locator("#chat-send").click()
    assert e.value.status==200
    actual=e.value.request.post_data_json;assert actual["text"]==q and actual["network_ceiling071"]=="local_only"
    expect(page.locator("#chat-history .bubble").last).to_contain_text(marker)
    expect(page.locator("#chat-send")).to_be_enabled()
   else:
    code,raw=api("chat_stream",{"text":q,"network_ceiling071":"local_only"});assert code==200
    replies=[x["result"] for x in map(json.loads,raw.splitlines()) if "result" in x];assert len(replies)==1 and marker in replies[0]["answer"]
   h=obj("chat_history",{})["history"];assert h[-2]["content"]==q and marker in h[-1]["content"];return h[-1]
  def offer(folder,parent=None,confirmation=True,status=200):
   return obj("restore079_offer",{"name":"Kopia.zip","size":len(raw),"parent":str(parent or dest),"folder":folder,"confirmation":confirmation},status=status)
  def upload(a,digest=None,status=200):
   code,b=api("restore079_attach_bytes",raw=raw,headers={"Content-Type":"application/octet-stream","X-Bob-Restore-Token":a["token"],"X-Bob-Restore-SHA256":digest or sha(raw)})
   assert code==status,(code,status);return json.loads(b)
  def commit(review,status=200,confirmation=True):
   return obj("restore079_commit",{"token":review["token"],"review_sha":review["review_sha"],"confirmation":confirmation},status)
  def show_review(folder):
   assert page
   page.locator("#restore079-file").set_input_files(str(archive))
   page.locator("#restore079-parent").fill(str(dest));page.locator("#restore079-folder").fill(folder)
   with page.expect_response(lambda r:r.request.method=="POST" and urllib.parse.urlsplit(r.url).path=="/api/restore079_attach_bytes",timeout=60000) as e:
    page.locator("#restore079-review").click()
   assert e.value.status==200;review=e.value.json()
   expect(page.locator("#restore079-commit")).to_be_visible()
   visible=page.locator("#restore079-inventory").inner_text()
   assert str(dest/folder) in visible and sha(raw) in visible
   assert all(x["path"] in visible and x["sha256"] in visible and x["crc32"] in visible for x in review["entries"])
   assert not (dest/folder).exists();return review
  def validate_review(review):
   assert review["phase"]=="review" and review["archive_sha256"]==sha(raw)
   assert {x["path"]:(x["size"],x["sha256"],x["crc32"]) for x in review["entries"]}==manifest
  try:
   if not a.http_only:
    from playwright.sync_api import sync_playwright,expect
    pw=sync_playwright().start();browser=pw.chromium.launch(headless=True,executable_path=str(a.browser))
    expect.set_options(timeout=60000)
   start();phase="old-user-note";send("Zapamiętaj, że lubię szare pudełka.","Zapamiętałem")
   phase="real-bob-export";row=send(PACK,"Przygotowałem lokalną kopię ZIP")
   assert "local_bundle069" in row
   if page:
    archive=d/"Kopia.zip"
    with page.expect_download(timeout=60000) as downloaded:
     page.get_by_text("Zapisz lokalną kopię (ZIP)",exact=True).click()
    downloaded.value.save_as(archive);raw=archive.read_bytes()
   else:
    code,raw=api("chat_archive",{"id":row["local_bundle069"]["id"]});assert code==200
    archive=d/"Kopia.zip";archive.write_bytes(raw)
   with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and set(z.namelist())==set(FILES) and len(z.namelist())==len(FILES)
    assert all(z.read(n)==b for n,b in FILES.items())
    manifest={i.filename:(i.file_size,sha(z.read(i)),f"{i.CRC:08x}") for i in z.infolist()}
   stable=snapshot(db);assert inv(src)==FILES
   assert any(row[0]=="personal_memory" and "szare pudełka" in row[1] for row in stable["chat_options"])
   phase="auth-origin";assert api("restore079_offer",raw=b"",headers={"X-Agent-Token":"wrong"})[0]==403
   assert api("restore079_offer",raw=b"",headers={"Origin":"http://example.invalid"})[0]==403
   assert api("restore079_offer",raw=b"",headers={"Origin":""})[0]==403
   assert list(dest.iterdir())==[] and snapshot(db)==stable
   phase="visible-review-and-commit"
   if page:
    page.locator("#tools-toggle").click();page.locator("#restore079-panel summary").click()
    review=show_review("Nowe");validate_review(review)
    assert snapshot(db)==stable
    # Missing confirmation is held without consuming the valid review.
    commit(review,status=400,confirmation=False);assert not (dest/"Nowe").exists()
    with page.expect_response(lambda r:r.request.method=="POST" and urllib.parse.urlsplit(r.url).path=="/api/restore079_commit",timeout=60000) as event:
     page.locator("#restore079-commit").click()
    assert event.value.status==200
    expect(page.locator("#restore079-status")).to_contain_text("Zapisano zweryfikowane pliki")
   else:
    review=upload(offer("Nowe"));validate_review(review);assert not (dest/"Nowe").exists()
    commit(review,status=400,confirmation=False);assert not (dest/"Nowe").exists();commit(review)
   assert inv(dest/"Nowe")==FILES and inv(src)==FILES and snapshot(db)==stable
   commit(review,status=400);offer("Nowe",status=400);assert inv(dest/"Nowe")==FILES
   phase="cancel-visible"
   if page:
    cancelled=show_review("Anulowane");validate_review(cancelled)
    page.locator("#restore079-discard").click();expect(page.locator("#restore079-status")).to_contain_text("Odrzucono")
   else:
    cancelled=upload(offer("Anulowane"));obj("restore079_discard",{"token":cancelled["token"]})
   commit(cancelled,status=400);assert not (dest/"Anulowane").exists()
   phase="actual-owner-turn-stale"
   stale=upload(offer("StaryCel"))
   if page:page.locator("#tools-toggle").click()
   send("Oblicz 13 + 19","32")
   commit(stale,status=400);assert not (dest/"StaryCel").exists()
   after_owner=snapshot(db)
   assert after_owner["chat_messages"][:-2]==stable["chat_messages"] and after_owner["chat_media"]==stable["chat_media"]
   assert [x for x in after_owner["chat_options"] if x[0]=="personal_memory"]==[x for x in stable["chat_options"] if x[0]=="personal_memory"]
   stable=after_owner
   phase="digest-and-stale-parent"
   bad=offer("Zly");upload(bad,digest="0"*64,status=400);upload(bad,status=400)
   parent=d/"replace-parent";parent.mkdir();q=upload(offer("Stary",parent));old=d/"old-parent";parent.rename(old);parent.mkdir()
   commit(q,status=400);assert list(parent.iterdir())==list(old.iterdir())==[]
   phase="expiry"
   if not a.http_only:
    expired=upload(offer("Wygasle"));start_time=time.monotonic();time.sleep(122)
    assert time.monotonic()-start_time>=121
    commit(expired,status=400);assert not (dest/"Wygasle").exists()
   phase="restart-no-replay";pending=upload(offer("Restart"));assert snapshot(db)==stable
   close();start();assert snapshot(db)==stable;commit(pending,status=400);assert not (dest/"Restart").exists()
   close();assert snapshot(db)==stable and inv(src)==FILES and inv(dest/"Nowe")==FILES
   assert set(x.name for x in dest.iterdir())=={"Nowe"} and not DENIED and not external and not page_errors
   result={"status":"PASS_ACTUAL_WINDOWS_EDGE_RESTORE079" if not a.http_only else "PASS_ACTUAL_HOST_HTTP_RESTORE079","actual_windows_edge":not a.http_only,"genuine_bob_zip":sha(raw),"members":manifest,"visible_review_commit_cancel":not a.http_only,"real_wall_expiry":not a.http_only,"auth_origin_denied":3,"confirmation_false_held":True,"wrong_digest_replay_cancel_stale_parent_restart_held":True,"actual_owner_turn_stale_held":True,"old_synthetic_personal_note_unchanged":True,"destination_exact":True,"source_and_existing_db_unchanged":True,"owned_children_reaped":len(closed),"external_page_requests":len(external),"python_nonloopback_attempts":len(DENIED),"page_errors":len(page_errors),"no_model":True,"calls":calls}
   assert len(closed)==2
  except BaseException as e:
   (out/"restore079-failure.txt").write_text(json.dumps({"phase":phase,"type":type(e).__name__,"closed_children":len(closed),"calls":calls,"external_page_requests":len(external),"page_errors":len(page_errors)},sort_keys=True),encoding="utf-8")
   raise
  finally:
   if ctx:ctx.close()
   if p is not None:
    try:
     if url and p.poll() is None:api("close",{});p.wait(timeout=15)
    finally:
     if p.poll() is None:p.terminate();p.wait(timeout=10)
     p.stdout.close();p.stderr.close()
   if browser:browser.close()
   if pw:pw.stop()
 # TemporaryDirectory cleaned after child/browser. No raw history or keys emitted.
 result["disposable_fixture_absent"]=not d.exists();assert result["disposable_fixture_absent"]
 (out/"restore079-summary.txt").write_text(json.dumps(result,ensure_ascii=False,sort_keys=True),encoding="utf-8")
 print(result["status"],flush=True)
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--child",action="store_true");parser.add_argument("--project",type=Path);parser.add_argument("--db",type=Path);parser.add_argument("--browser",type=Path);parser.add_argument("--proof-dir",type=Path);parser.add_argument("--http-only",action="store_true");args=parser.parse_args()
 if args.child:child(args)
 else:main(args)
