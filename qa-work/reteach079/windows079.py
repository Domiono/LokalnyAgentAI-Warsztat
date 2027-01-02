"""One cross-feature Windows Edge sequence; synthetic actual loopback source, no execution."""
import argparse,contextlib,hashlib,http.client,http.server,ipaddress,json,os,queue,sqlite3,subprocess,sys,tempfile,threading,time,urllib.parse,zipfile
from pathlib import Path
PIN="16a60fd58dc3af1437acd28130f0b14e5bdeffb270ab2bebf2be5b40cdf7ff43"
CASES=[
 ("Sprawdz zuzycie materialu","Podsumuj kolumne Litry w pliku Zestaw.csv","Zestaw.csv",b"X;Litry\nA;8\nB;13\n",b"X;Litry\nA;brak\n",b"X;Litry\nA;17\nB;2\n"),
 ("Pokaz stan kluczy rejestru","Sprawdz duplikaty kluczy w pliku Rejestr.json","Rejestr.json",b'{"a":1,"a":2}',b'{bad',b'{"a":4,"b":7}'),
]
AUDIT="Sprawdz wszystkie zapamietane odczyty projektu"
HELD="Zapamiętany odczyt nie został potwierdzony"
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
 import gui, intent_corrections066 as lessons
 from agent import Workspace,Memory
 assert os.environ["BOB_DISPOSABLE_HISTORY"]=="1"
 def noexec(e,a):
  if e in ("subprocess.Popen","os.system","os.exec","os.posix_spawn"):
   DENIED.append(e);raise AssertionError("source execution forbidden")
 sys.addaudithook(noexec)
 original=lessons.baseline.observe
 def observe(w,p):
  with a.counter.open("ab") as f:f.write(b"1\n")
  return original(w,p)
 lessons.baseline.observe=observe
 gui.serve(gui.State(Workspace(a.project),Memory(str(a.db)),NoModel(),False),True)
 assert not DENIED
def main(a):
 assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
 if not a.http_only:
  assert os.name=="nt" and a.browser.is_file() and sha(a.browser.read_bytes())==PIN
 assert a.proof_dir.is_dir()
 out=a.proof_dir/"native-runtime";out.mkdir(exist_ok=True)
 phase="startup";external=[];page_errors=[];closed=[];calls=[];p=url=page=ctx=browser=pw=None
 with tempfile.TemporaryDirectory(prefix="reteach079-") as td:
  d=Path(td).resolve(strict=True);src=d/"source";src.mkdir();dest=d/"destination";dest.mkdir();home=d/"home";home.mkdir();db=d/"memory.sqlite"
  foreign=d/"foreign";foreign.mkdir();counter=d/"reads.txt";counter.touch()
  for c in CASES:
   for project_dir in (src,foreign):(project_dir/c[2]).write_bytes(c[3])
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
  def start(project=src):
   nonlocal p,url,ctx,page
   assert p is None
   p=subprocess.Popen([sys.executable,"-u",str(Path(__file__).resolve()),"--child","--project",str(project),"--db",str(db),"--counter",str(counter)],cwd=str(d),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding="utf-8",errors="strict")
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
   h=obj("chat_history",{})["history"];assert h[-2]["content"]==("Poprawka intencji projektu" if q.startswith(("Naucz sie poprawki intencji:","Zastap poprawke intencji:")) else q) and marker in h[-1]["content"];return h[-1]
  import datetime
  import intent_health067 as health
  import intent_corrections066 as lessons
  from agent import digest
  def read_count():return len(counter.read_bytes().splitlines())
  def rows():
   with contextlib.closing(sqlite3.connect(db)) as c:
    data=dict(c.execute("SELECT name,value FROM chat_options"))
   return lessons.load(data.get(lessons.KEY,"{}")),health.load(data.get(health.KEY,"{}"))
  def teach(c,replace=False,command=None):
   return ("Zastap poprawke intencji: " if replace else "Naucz sie poprawki intencji: ")+c[0]+" => "+(command or c[1])
  def negatives():
   return {k:v for k,v in rows()[1].items() if v[2]!="valid"}
  try:
   if not a.http_only:
    from playwright.sync_api import sync_playwright,expect
    pw=sync_playwright().start();browser=pw.chromium.launch(headless=True,executable_path=str(a.browser))
    expect.set_options(timeout=60000)
   c1,c2=CASES
   phase="foreign-seed";start(foreign);send(teach(c1),"Zapamiętałem poprawkę")
   (foreign/c1[2]).write_bytes(c1[4]);send(AUDIT,"wstrzymane 1")
   f_l,f_h=rows();assert len(f_l)==1 and len(f_h)==1
   foreign_key=next(iter(f_l));foreign_entry=next(iter(f_h));foreign_bytes=inv(foreign)
   close()
   phase="local-seed";start()
   for c in CASES:send(teach(c),"Zapamiętałem poprawkę");(src/c[2]).write_bytes(c[4])
   old_audit=send(AUDIT,"wstrzymane 2")["content"]
   l,h=rows();assert len(l)==2 and len(h)==3 and l[foreign_key]==f_l[foreign_key] and h[foreign_entry]==f_h[foreign_entry]
   local=next(k for k in l if k!=foreign_key)
   keys=[health.key(local,health.definition(l[local][lessons.key(c[0])])) for c in CASES]
   assert all(h[k][2]=="incomplete" for k in keys)
   phase="failed-replacement";send(c1[0],HELD);send(teach(c1,True),lessons.BAD);assert rows()==(l,h)
   (src/c1[2]).write_bytes(c1[5]);before=read_count();send(c1[0],HELD);assert read_count()==before
   phase="explicit-csv-reteach";before=read_count()
   prev=datetime.datetime.fromtimestamp(h[keys[0]][3]/1000,datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
   answer=send(teach(c1,True),"Wcześniejsza kontrola tej samej definicji")["content"]
   assert prev in answer and "odczyt niepełny" in answer and "nie przeprowadziłem pełnego audytu" in answer and read_count()==before+1
   if page:expect(page.locator("#chat-history .bubble").last).to_contain_text(prev)
   la,ha=rows();assert la==l and set(ha)==set(h) and ha[keys[0]][2]=="valid" and ha[keys[0]][:2]==h[keys[0]][:2] and ha[keys[0]][3]>=h[keys[0]][3] and ha[keys[0]][4] and all(ha[k]==h[k] for k in h if k!=keys[0])
   before=read_count();send(c1[0],c1[1]);send(c2[0],HELD);assert read_count()==before
   phase="explicit-json-reteach";(src/c2[2]).write_bytes(c2[5]);before=read_count()
   prev2=datetime.datetime.fromtimestamp(h[keys[1]][3]/1000,datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
   ans2=send(teach(c2,True),"Wcześniejsza kontrola tej samej definicji")["content"]
   assert prev2 in ans2 and "odczyt niepełny" in ans2 and "nie przeprowadziłem pełnego audytu" in ans2 and read_count()==before+1
   if page:expect(page.locator("#chat-history .bubble").last).to_contain_text(prev2)
   lb,hb=rows();assert lb==l and hb[keys[0]]==ha[keys[0]] and hb[foreign_entry]==h[foreign_entry] and hb[keys[1]][2]=="valid" and hb[keys[1]][:2]==h[keys[1]][:2] and hb[keys[1]][3]>=h[keys[1]][3] and hb[keys[1]][4]
   phase="restart-advisory";close();start();assert rows()==(lb,hb)
   persisted=obj("chat_history",{})["history"];assert all(x in [r["content"] for r in persisted] for x in (old_audit,answer,ans2))
   if page:
    expect(page.locator("#chat-history .bubble").filter(has_text=prev).first).to_be_visible()
    expect(page.locator("#chat-history .bubble").filter(has_text=prev2).first).to_be_visible()
   before=read_count();send(c1[0],c1[1]);send(c2[0],c2[1]);assert read_count()==before
   phase="changed-definition";new=src/"Inny.csv";new.write_bytes(c1[5]);send(teach(c1,True,c1[1].replace(c1[2],new.name)),"Zapamiętałem poprawkę")
   lc,hc=rows();assert hc==hb and lc[foreign_key]==lb[foreign_key] and lc[local][lessons.key(c2[0])]==lb[local][lessons.key(c2[0])]
   send("Pokaz wyniki audytu odczytow projektu","bez audytu 1")
   phase="foreign-restart";close();start(foreign);assert rows()==(lc,hc);before=read_count();send(c1[0],HELD);assert read_count()==before
   close();assert inv(foreign)==foreign_bytes and inv(src)=={c1[2]:c1[5],c2[2]:c2[5],"Inny.csv":c1[5]} and not DENIED and not external and not page_errors
   result={"status":"PASS_ACTUAL_WINDOWS_EDGE_RETEACH079" if not a.http_only else "PASS_ACTUAL_HOST_HTTP_RETEACH079","actual_windows_edge":not a.http_only,"two_exact_definitions_reverified":True,"old_negative_status_timestamp_in_reply":True,"old_negative_timestamp_visible":not a.http_only,"one_observation_per_reteach":True,"advisory_zero_extra_observations":True,"failed_replacement_and_repair_alone_held":True,"other_and_foreign_health_rows_unchanged":True,"changed_definition_no_inherited_audit":True,"restart_history_and_advisory":True,"foreign_restart_held":True,"source_bytes_exact":True,"owned_children_reaped":len(closed),"external_page_requests":len(external),"python_nonloopback_attempts":len(DENIED),"page_errors":len(page_errors),"no_model_or_source_exec":True,"calls":calls}
   assert len(closed)==4
  except BaseException as e:
   (out/"reteach079-failure.txt").write_text(json.dumps({"phase":phase,"type":type(e).__name__,"closed_children":len(closed),"calls":calls,"external_page_requests":len(external),"page_errors":len(page_errors)},sort_keys=True),encoding="utf-8")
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
 (out/"reteach079-summary.txt").write_text(json.dumps(result,ensure_ascii=False,sort_keys=True),encoding="utf-8")
 print(result["status"],flush=True)
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--child",action="store_true");parser.add_argument("--project",type=Path);parser.add_argument("--db",type=Path);parser.add_argument("--counter",type=Path);parser.add_argument("--browser",type=Path);parser.add_argument("--proof-dir",type=Path);parser.add_argument("--http-only",action="store_true");args=parser.parse_args()
 if args.child:child(args)
 else:main(args)
