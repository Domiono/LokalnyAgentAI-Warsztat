"""One cross-feature Windows Edge sequence; synthetic actual loopback source, no execution."""
import argparse,contextlib,hashlib,http.client,http.server,ipaddress,json,os,queue,sqlite3,subprocess,sys,tempfile,threading,time,urllib.parse,zipfile
from pathlib import Path
PIN="16a60fd58dc3af1437acd28130f0b14e5bdeffb270ab2bebf2be5b40cdf7ff43"
FILES={"Price.py":b"def discount(a,b):\n    return a*(1-b)\n","Opis.md":"# Próbny opis\nDane fikcyjne.\n".encode()}
PACK="Spakuj Price.py i Opis.md do ZIP"
PREP="Popraw rabat w pliku Price.py zeby 20 oznaczalo 20 procent"
URL="https://larch-doc.example.net/motor"
HOST="larch-doc.example.net";PATH="/motor"
BODY="Moc znamionowa silnika Modrzew wynosi 17 kW wedlug instrukcji."
PAGE=("<html><head><title>Moc znamionowa silnika Modrzew 91 kW</title><meta name='description' content='Moc znamionowa silnika Modrzew 83 kW'></head><body><main><p>"+BODY+"</p><p hidden>Moc znamionowa silnika Modrzew 77 kW</p></main></body></html>").encode()
QUERY="moc znamionowa silnika Modrzew"
TRACE=[[HOST,PATH]]
class Source(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  assert [self.headers["Host"],self.path]==TRACE[0]
  self.server.trace.append([self.headers["Host"],self.path])
  self.send_response(200);self.send_header("Content-Type","text/html");self.send_header("Content-Length",str(len(PAGE)));self.end_headers();self.wfile.write(PAGE)
class Pinned(http.client.HTTPConnection):
 def __init__(self,h,port,timeout):super().__init__("127.0.0.1",port,timeout=timeout);self.public=h
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):
  assert m=="GET" and body is None and not encode_chunked and [self.public,p]==TRACE[0]
  return super().request(m,p,body,headers={**(headers or {}),"Host":self.public},encode_chunked=encode_chunked)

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
 import gui,web_search,public_web
 from agent import Workspace,Memory
 assert os.environ["BOB_DISPOSABLE_HISTORY"]=="1"
 def noexec(e,a):
  if e in ("subprocess.Popen","os.system","os.exec","os.posix_spawn"):
   DENIED.append(e);raise AssertionError("source execution forbidden")
 sys.addaudithook(noexec)
 web_search.PinnedHTTPS=public_web.PinnedHTTPS=lambda h,ip,timeout:Pinned(h,a.port,timeout)
 web_search.pinned_ip=public_web.pinned_ip=lambda h:"93.184.216.34"
 gui.serve(gui.State(Workspace(a.project),Memory(str(a.db)),NoModel(),False),True)
 assert not DENIED
def main(a):
 assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
 if not a.http_only:
  assert os.name=="nt" and a.browser.is_file() and sha(a.browser.read_bytes())==PIN
 assert a.proof_dir.is_dir()
 out=a.proof_dir/"native-runtime";out.mkdir(exist_ok=True)
 phase="startup";external=[];page_errors=[];closed=[];calls=[];p=url=page=ctx=browser=pw=None
 with tempfile.TemporaryDirectory(prefix="coexist079-") as td:
  d=Path(td).resolve(strict=True);src=d/"source";src.mkdir();dest=d/"destination";dest.mkdir();home=d/"home";home.mkdir();db=d/"memory.sqlite"
  for n,b in FILES.items():q=src/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
  env={**os.environ,"HOME":str(home),"USERPROFILE":str(home),"LOCALAPPDATA":str(home),"APPDATA":str(home),"PYTHONUTF8":"1","PYTHONDONTWRITEBYTECODE":"1"}
  sv=http.server.HTTPServer(("127.0.0.1",0),Source);sv.trace=[]
  serving=threading.Thread(target=sv.serve_forever,daemon=True);serving.start()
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
   p=subprocess.Popen([sys.executable,"-u",str(Path(__file__).resolve()),"--child","--project",str(src),"--db",str(db),"--port",str(sv.server_port)],cwd=str(d),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding="utf-8",errors="strict")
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
  def send(q,marker,scope="local_only"):
   if page:
    page.locator("#turn-ceiling071").select_option(scope)
    editor=page.locator("#chat-input");editor.fill(q);assert editor.input_value()==q
    with page.expect_response(lambda r:r.request.method=="POST" and urllib.parse.urlsplit(r.url).path=="/api/chat_stream",timeout=60000) as e:
     page.locator("#chat-send").click()
    assert e.value.status==200
    actual=e.value.request.post_data_json;assert actual["text"]==q and actual["network_ceiling071"]==scope
    expect(page.locator("#chat-history .bubble").last).to_contain_text(marker)
    expect(page.locator("#chat-send")).to_be_enabled()
   else:
    code,raw=api("chat_stream",{"text":q,"network_ceiling071":scope});assert code==200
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
   start();phase="real-bob-export";row=send(PACK,"Przygotowałem lokalną kopię ZIP")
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
   assert inv(src)==FILES and sv.trace==[]
   def tools(opened):
    if page:
     target=page.locator("#restore079-panel summary" if opened else "#chat-input")
     if not target.is_visible():page.locator("#tools-toggle").click()
     expect(target).to_be_visible()
     if opened and page.locator("#restore079-panel").get_attribute("open") is None:target.click()
   phase="initial-review"
   if page:tools(True);old=show_review("StaraZgoda")
   else:old=upload(offer("StaraZgoda"))
   validate_review(old);assert list(dest.iterdir())==[]
   phase="draft-outstanding-hold";tools(False);send(PREP,"Przygotowałem ograniczoną poprawkę")
   info=obj("info",{});assert len(info["proposals"])==1
   proposal=info["proposals"][0];assert proposal["path"]=="Price.py"
   stable=snapshot(db);assert inv(src)==FILES
   commit(old,status=400)
   if page:
    tools(True);page.locator("#restore079-file").set_input_files(str(archive));page.locator("#restore079-parent").fill(str(dest));page.locator("#restore079-folder").fill("PodczasPoprawki")
    with page.expect_response(lambda r:r.request.method=="POST" and urllib.parse.urlsplit(r.url).path=="/api/restore079_offer",timeout=60000) as event:
     page.locator("#restore079-review").click()
    assert event.value.status==400
    expect(page.locator("#restore079-status")).to_contain_text("Nie potwierdzono")
    expect(page.locator("#restore079-commit")).to_be_hidden()
   else:offer("PodczasPoprawki",status=400)
   assert obj("info",{})["proposals"]==[proposal] and snapshot(db)==stable and list(dest.iterdir())==[] and inv(src)==FILES
   phase="explicit-cancel";tools(False);send("Odrzuć poprawkę","Odrzuciłem")
   assert obj("info",{})["proposals"]==[] and inv(src)==FILES
   phase="new-review-before-source"
   if page:tools(True);old=show_review("PrzedBadaniem")
   else:old=upload(offer("PrzedBadaniem"))
   validate_review(old);assert sv.trace==[] and list(dest.iterdir())==[]
   phase="new-source-invalidates";tools(False);send("Otworz "+URL,"Odczytałem publiczną stronę:",scope="legacy")
   assert sv.trace==TRACE
   with contextlib.closing(sqlite3.connect(db)) as c:
    anchor=json.loads(c.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
   assert anchor["url"]==URL and anchor["page_body_indexes069"]
   commit(old,status=400);assert list(dest.iterdir())==[]
   phase="exact-local-source";row=send("Znajdz na tej stronie "+QUERY,BODY)
   assert BODY in row["content"] and all(z not in row["content"] for z in ("91 kW","83 kW","77 kW")) and sv.trace==TRACE
   phase="fresh-restore"
   if page:tools(True);review=show_review("Nowe")
   else:review=upload(offer("Nowe"))
   validate_review(review);stable=snapshot(db);assert list(dest.iterdir())==[]
   if page:
    with page.expect_response(lambda r:r.request.method=="POST" and urllib.parse.urlsplit(r.url).path=="/api/restore079_commit",timeout=60000) as event:
     page.locator("#restore079-commit").click()
    assert event.value.status==200
    expect(page.locator("#restore079-status")).to_contain_text("Zapisano zweryfikowane pliki")
   else:commit(review)
   assert inv(src)==FILES and inv(dest/"Nowe")==FILES and snapshot(db)==stable and obj("info",{})["proposals"]==[] and sv.trace==TRACE
   phase="restart-history";close();start();assert snapshot(db)==stable and inv(dest/"Nowe")==FILES
   commit(review,status=400)
   row=send("Przeszukaj zapisane strony "+QUERY,BODY)
   assert BODY in row["content"] and all(z not in row["content"] for z in ("91 kW","83 kW","77 kW")) and sv.trace==TRACE
   assert URL in row.get("sources",[]) and inv(src)==FILES and inv(dest/"Nowe")==FILES
   close();assert set(x.name for x in dest.iterdir())=={"Nowe"} and not DENIED and not external and not page_errors
   result={"status":"PASS_ACTUAL_WINDOWS_EDGE_COEXIST079" if not a.http_only else "PASS_ACTUAL_HOST_HTTP_COEXIST079","actual_windows_edge":not a.http_only,"genuine_bob_zip":sha(raw),"members":manifest,"draft_outstanding_restore_held":True,"draft_and_source_unchanged_until_explicit_cancel":True,"new_source_invalidates_old_restore":True,"actual_synthetic_gets":len(sv.trace),"exact_trace":sv.trace,"local_followup_and_restart_extra_get":0,"local_body_not_metadata_or_hidden":True,"fresh_restore_exact_and_history_unchanged":True,"restart_history_and_outputs_exact":True,"owned_children_reaped":len(closed),"external_page_requests":len(external),"python_nonloopback_attempts":len(DENIED),"page_errors":len(page_errors),"no_model_or_source_exec":True,"calls":calls}
   assert len(closed)==2
  except BaseException as e:
   (out/"coexist079-failure.txt").write_text(json.dumps({"phase":phase,"type":type(e).__name__,"closed_children":len(closed),"calls":calls,"external_page_requests":len(external),"page_errors":len(page_errors)},sort_keys=True),encoding="utf-8")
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
   sv.shutdown();sv.server_close();serving.join(timeout=10);assert not serving.is_alive()
 # TemporaryDirectory cleaned after child/browser. No raw history or keys emitted.
 result["disposable_fixture_absent"]=not d.exists();assert result["disposable_fixture_absent"]
 (out/"coexist079-summary.txt").write_text(json.dumps(result,ensure_ascii=False,sort_keys=True),encoding="utf-8")
 print(result["status"],flush=True)
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--child",action="store_true");parser.add_argument("--project",type=Path);parser.add_argument("--db",type=Path);parser.add_argument("--port",type=int);parser.add_argument("--browser",type=Path);parser.add_argument("--proof-dir",type=Path);parser.add_argument("--http-only",action="store_true");args=parser.parse_args()
 if args.child:child(args)
 else:main(args)
