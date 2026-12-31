"""Actual desktop dialogue and decoded chat image proof."""
import os,sys,subprocess,tempfile,shutil,base64,sqlite3,json
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from natural_chart_fixture069 import FILES,STEPS,MUTATIONS,verify_image
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 for name,raw in FILES.items():(d/name).write_bytes(raw)
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 def cp():
  with closing(sqlite3.connect(d/'memory.sqlite')) as db,closing(db.execute("SELECT value FROM chat_options WHERE name='local_goal_checkpoint068'")) as rows:return rows.fetchone()[0]
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   expected=dict(FILES);saved=None
   for i,(q,frags,path) in enumerate(STEPS):
    for name,raw in MUTATIONS.get(i,{}).items():(d/name).write_bytes(raw);expected[name]=raw
    before=page.locator('#chat-history .bubble').count()
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last
    for f in frags:expect(last).to_contain_text(f)
    expect(page.locator('#chat-send')).to_be_enabled()
    if i==0:saved=cp()
    else:assert saved==cp()
    if path:
     img=last.locator("img").first;expect(img).to_be_visible();img.scroll_into_view_if_needed()
     data=img.evaluate("""(e)=>{const c=document.createElement('canvas');c.width=e.naturalWidth;c.height=e.naturalHeight;c.getContext('2d').drawImage(e,0,0);return c.toDataURL('image/png').split(',')[1]}""")
     raw=base64.b64decode(data);verify_image(raw,i,path);(ROOT/("naturalchart069-"+str(i)+"-actual.png")).write_bytes(raw)
    else:expect(last.locator("img")).to_have_count(0)
    page.screenshot(path=str(ROOT/("naturalchart069-"+str(i)+".png")))
   assert {n:(d/n).read_bytes() for n in FILES}==expected
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
print("PASS Windows actual local chart dialogue, exact chart pixels and unchanged historical checkpoint")
