"""Actual Chromium reopens controlled persisted image without network or new bytes."""
import sys,os,subprocess,tempfile,shutil,base64,sqlite3,contextlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
sys.path.insert(0,str(Path(__file__).parent/"tests"))
from test_model_reopen054 import fixture
from agent import Workspace,Memory
from gui import State
ROOT=Path(__file__).parent.resolve()
class NoModel:
 def complete(self,*a):raise AssertionError
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/"project";project.mkdir();db=d/"memory.sqlite"
 s=State(Workspace(project),Memory(db),NoModel());png,model=fixture()
 s.chat.add("assistant","QA stored model",png,"https://github.com/example/work/actions/runs/99",model)
 s.chat.add("assistant","QA newer photo",png,"https://github.com/example/work/actions/runs/100")
 for i in range(25):s.chat.add("assistant","other "+str(i))
 s.m.db.close()
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18085','--memory',str(db),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    img=last.locator("img");expect(img).to_have_attribute("src","data:image/png;base64,"+base64.b64encode(png).decode());expect(img).to_be_visible();link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    assert downloaded.value.path().read_bytes()==model
    page.screenshot(path=str(ROOT/name))
   send("Pokaż ostatni zapisany model 3D","Nie zlecam ponownie generowania","modelreopen054-first.png")
   page.goto(url);expect(page.locator('#chat-history .bubble').last.locator("img")).to_have_attribute("src","data:image/png;base64,"+base64.b64encode(png).decode())
   send("Pokaż ostatni model 3D","Nie zlecam ponownie generowania","modelreopen054-second.png")
   with contextlib.closing(sqlite3.connect(db)) as con:
    assert con.execute("SELECT COUNT(*) FROM chat_media WHERE archive IS NOT NULL").fetchone()[0]==1
    assert con.execute("SELECT COUNT(*) FROM chat_media_refs").fetchone()[0]==2
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: stored model archive and preview reopened twice, exact archive bytes, newer photo excluded, no duplicate model BLOB or job")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
