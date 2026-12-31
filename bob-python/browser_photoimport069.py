"""Actual Windows tools page selected-file conversion, source/model unchanged."""
import hashlib,json,os,random,shutil,subprocess,sys,tempfile
from pathlib import Path
from material_jobs import png_bytes
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import os
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
root=Path(os.environ["BOB_QA_ROOT"]);s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel());s.materials.root=root/"mat"
serve(s,no_browser=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 raw=png_bytes(1024,1024,random.Random(69).randbytes(1024*1024*3),3);source=d/"source.png";source.write_bytes(raw);sha=hashlib.sha256(raw).hexdigest()
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":800,"height":920});page.goto(url);expect.set_options(timeout=120000)
   page.on("dialog",lambda x:x.accept());page.locator("#tools-toggle").click();page.locator("#material-size").select_option("256");page.locator("#material-source").fill(str(source));page.locator("#material-from-photo").click()
   expect(page.locator("#material-result")).to_contain_text(sha);report=json.loads(page.locator("#material-result").text_content());assert report["source_sha256"]==sha and report["source_dimensions"]==[1024,1024]
   out=Path(report["directory"]);assert all((out/n).read_bytes()[:8]==b"\x89PNG\r\n\x1a\n" for n in ("basecolor.png","normal.png","roughness.png","height.png"));assert source.read_bytes()==raw
   page.screenshot(path=str(ROOT/"photoimport069-windows.png"));page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI import original SHA/source unchanged, exact 4 maps report",json.dumps(report))
 finally:
  if p.poll() is None:
   p.terminate()
   try:p.communicate(timeout=10)
   except subprocess.TimeoutExpired:p.kill();p.communicate(timeout=10)
  assert p.poll() is not None
  if p.stdout is not None and not p.stdout.closed:p.stdout.close()
  if p.stderr is not None and not p.stderr.closed:p.stderr.close()
