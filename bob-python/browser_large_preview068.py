"""Actual desktop preview scaling, binary transfer, exact PNG/ZIP and URL cleanup."""
import os,sys,subprocess,tempfile,shutil,json,re,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import os,json,hashlib
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
from large_preview_fixture068 import png,archive
root=Path(os.environ["BOB_QA_ROOT"]);s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel())
mapping={}
for i in range(5):
 image=png(i+42);z=archive(i+42)
 (root/f"{i}.png").write_bytes(image);(root/f"{i}.zip").write_bytes(z)
 mid=s.chat.add("assistant",f"QA large {i}",image,archive=z)
 stored=s.m.db.execute("SELECT png FROM chat_media WHERE message_id=?",(mid,)).fetchone()[0]
 assert stored==image
 mapping[str(mid)]={"index":i,"length":len(image),"sha256":hashlib.sha256(image).hexdigest()}
(root/"fixture-map.json").write_text(json.dumps(mapping))
serve(s,no_browser=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  mapping=json.loads((d/"fixture-map.json").read_text())
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":800,"height":920},accept_downloads=True);responses=[];archives=[];finished={}
   def onresponse(r):
    if r.url.endswith("/api/chat_media"):responses.append(r)
    if r.url.endswith("/api/chat_archive"):archives.append(r)
   def onfinished(req):
    if not req.url.endswith("/api/chat_media"):return
    mid=str(req.post_data_json["id"])
    try:
     r=req.response();body=r.body()
     finished[mid]={"length":len(body),"sha256":hashlib.sha256(body).hexdigest()}
    except Exception as exc:finished[mid]={"inspector_error":str(exc)}
   page.on("response",onresponse);page.on("requestfinished",onfinished);response=page.goto(url);expect.set_options(timeout=60000)
   csp=response.headers["content-security-policy"];assert "img-src data: blob:" in csp and "'unsafe-eval'" not in csp and "'unsafe-inline'" not in csp and "connect-src 'self'" in csp
   rows=page.locator("#chat-history .bubble");expect(rows).to_have_count(5)
   def row(i):return rows.filter(has_text=f"QA large {i}")
   def check_view(i):
    img=row(i).locator("img");expect(img).to_have_count(1)
    expect(img).to_have_attribute("src",re.compile(r"^blob:"))
    assert img.evaluate("x => [x.naturalWidth,x.naturalHeight]")==[768,768] or img.evaluate("async x => {await x.decode();return [x.naturalWidth,x.naturalHeight]}")==[768,768]
    return img.get_attribute("src")
   def can_load(src):
    return page.evaluate("src => new Promise(resolve=>{const img=new Image();img.onload=()=>resolve(true);img.onerror=()=>resolve(false);img.src=src;})",src)
   urls={i:check_view(i) for i in range(1,5)}
   assert len(responses)==4 and not archives
   for r in responses:
    mid=str(r.request.post_data_json["id"]);expected=mapping[mid]
    assert r.headers["content-type"]=="image/png" and int(r.headers["content-length"])==expected["length"],(mid,r.headers,expected)
    observed=finished.get(mid)
    print("Network body inspector",mid,"fixture",expected,"observed",observed,flush=True)
   assert page.evaluate("() => previewCache.size")==0
   assert can_load(urls[1])
   # Compare every original Blob actually consumed by the browser. CDP's body
   # inspector is separately diagnostic because its finite response cache can
   # evict concurrent multi-MiB payloads; do not infer data from a thumbnail.
   for i in range(1,5):
    with page.expect_download() as downloaded:row(i).get_by_text("Zapisz obraz (PNG)").click()
    dest=d/f"actual-{i}.png";downloaded.value.save_as(str(dest));actual=dest.read_bytes();expected=(d/f"{i}.png").read_bytes()
    assert actual==expected,(i,len(actual),hashlib.sha256(actual).hexdigest(),len(expected),hashlib.sha256(expected).hexdigest())
    print("Exact consumed browser PNG",i,len(actual),hashlib.sha256(actual).hexdigest(),flush=True)
   # Check exact transfer bytes independently of CDP response cache.
   import urllib.request
   base,token=url.split("/#",1)
   for mid,expected in mapping.items():
    req=urllib.request.Request(base+"/api/chat_media",data=json.dumps({"id":int(mid),"preview_only":True,"binary_large068":True}).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token},method="POST")
    with urllib.request.urlopen(req,timeout=30) as raw:
     assert raw.headers["Content-Type"]=="image/png"
     body=raw.read();assert body==(d/f"{expected['index']}.png").read_bytes(),(mid,len(body),hashlib.sha256(body).hexdigest(),expected)
   
   with page.expect_download() as downloaded:row(4).get_by_text("Zapisz pliki (ZIP)").click()
   dest=d/"actual.zip";downloaded.value.save_as(str(dest));assert dest.read_bytes()==(d/"4.zip").read_bytes() and len(archives)==1
   page.screenshot(path=str(ROOT/"largepreview068-initial.png"))
   row(0).get_by_text("Pokaż podgląd",exact=True).click();url0=check_view(0)
   # FIFO eviction may target the first large request; actual open Map order is
   # controlled by chronological initial calls, not async image completion.
   expect(row(1).locator("img")).to_have_count(0);assert not can_load(urls[1]);assert can_load(url0)
   with page.expect_download() as downloaded:row(0).get_by_text("Zapisz obraz (PNG)").click()
   dest=d/"reopened.png";downloaded.value.save_as(str(dest));assert dest.read_bytes()==(d/"0.png").read_bytes()
   row(1).get_by_text("Pokaż podgląd",exact=True).click();new1=check_view(1);assert new1!=urls[1] and can_load(new1)
   page.screenshot(path=str(ROOT/"largepreview068-reopened.png"))
   page.on("dialog",lambda x:x.accept());page.locator("#tools-toggle").click();page.locator("#chat-clear").click()
   expect(rows).to_have_count(0);assert not can_load(new1) and not can_load(url0) and page.evaluate("() => openPreviews.size===0 && previewCache.size===0")
   page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual desktop browser: all large visible PNG dimensions 768x768, binary exact originals/ZIP, no large base64 cache, actual revoked thumbnail URLs after eviction/clear, exact reopen download.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
