"""Actual Windows Chromium, mock only inference; verifies both fresh and stale sources."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script=r'''
import os
from pathlib import Path
import gui
from agent import Workspace,Memory
import chat_agent,agent
gui.public_status=lambda:True
chat_agent.preview_mode=lambda:False
agent.preview_mode=lambda:False
root=Path(os.environ["BOB_QA_ROOT"])
class Model:
    def edit_file(self,path,original,task,lessons,error):
        if path=="stale.gd":
            (root/path).write_text(original+"# external edit\n")
            return original.replace("hour + delta","fposmod(hour + delta, 24.0)")
        if "Operator %" in error:
            return original.replace("hour + delta","fposmod(hour + delta, 24.0)")
        return original.replace("hour + delta","(hour + delta) % 24")
gui.serve(gui.State(Workspace(root),Memory(str(root.parent/"private.sqlite")),Model()),no_browser=True)
'''
source=b"extends RefCounted\nfunc step_clock(hour: float, delta: float) -> float:\n    return hour + delta\n"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);root=d/"project";root.mkdir();fixture=root/"clock.gd";fixture.write_bytes(source)
 (root/"stale.gd").write_bytes(source)
 env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":str(root)}
 def launch():
  p=subprocess.Popen([sys.executable,'-c',script],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  return p,p.stdout.readline().strip().split("adres: ",1)[1]
 def close(page,p):
  page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");page.close();p.communicate(timeout=20);assert p.returncode==0
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
  expect.set_options(timeout=60000)
  errors=[]
  def open_page(url):
   page=browser.new_page(viewport={'width':480,'height':920});page.on("pageerror",lambda e:errors.append(str(e)));page.on("dialog",lambda dlg:dlg.accept());page.goto(url);return page
  def send(page,text,expected):
   page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble').last).to_contain_text(expected);expect(page.locator('#chat-send')).to_be_enabled()
  p,url=launch()
  try:
   page=open_page(url)
   send(page,"Napraw kod w stale.gd","Plik zmienił się od odczytu");assert b"external edit" in (root/"stale.gd").read_bytes()
   page.screenshot(path=str(ROOT/"batch050-stale.png"))
   send(page,"Napraw kod w clock.gd","Możesz do niej wrócić");assert fixture.read_bytes()==source
   send(page,"Pokaż ostatnią poprawkę","Propozycja czeka");expect(page.locator('#chat-history .bubble').last).to_contain_text("fposmod");assert fixture.read_bytes()==source
   page.screenshot(path=str(ROOT/"batch050-evidence-pending.png"));close(page,p)
   p,url=launch();page=open_page(url)
   send(page,"Wróć do ostatniej poprawki","Poprawka czeka");assert fixture.read_bytes()==source
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   assert fixture.read_bytes()==source.replace(b"hour + delta",b"fposmod(hour + delta, 24.0)")
   send(page,"Pokaż ostatnią poprawkę","Zapis potwierdzony");expect(page.locator('#chat-history .bubble').last).to_contain_text("fposmod");page.screenshot(path=str(ROOT/"batch050-evidence-saved.png"))
   calc=root/"calc.py";original=b"def divide(a,b):\n    return a / b\n";calc.write_bytes(original)
   send(page,"Dzielenie przez zero powoduje błąd. Przy dzielniku 0 ma zwracać 0. Popraw.","bez uruchamiania modelu");assert calc.read_bytes()==original
   send(page,"Pokaż ostatnią poprawkę","Propozycja czeka");expect(page.locator('#chat-history .bubble').last).to_contain_text("return 0 if b == 0 else a / b")
   page.screenshot(path=str(ROOT/"batch050-zero.png"));close(page,p);assert not errors,errors
   print("PASS actual Windows browser: stale model proposal blocked, invalid float modulo retried, named draft restored after unrelated evidence and restart, saved evidence and zero-divisor proposal. Mock inference; real files.",flush=True)
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
   browser.close()
