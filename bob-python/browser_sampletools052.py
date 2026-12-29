"""Actual Windows UI then real browser execution of trusted offline templates."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir()
 src=b"def total(price, discount):\n    return price * (1-discount)\n";(project/"price.py").write_bytes(src)
 env={**os.environ,"HOME":td,"USERPROFILE":td};env.pop("LOCAL_AGENT_MODEL_MODE",None)
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18080','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble').last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name))
    assert (project/"price.py").read_bytes()==src
   send("Sprawdź funkcję total w pliku price.py dla 100; 0,1 oczekuję 90","Przykład zgodny","sample052-pass.png")
   send("Sprawdź funkcję total w pliku price.py dla 100; 0,1 oczekuję 80","Przykład niezgodny","sample052-fail.png")
   send("Utwórz prosty kalkulator HTML w pliku calc.html","Zatwierdź zapis","tool052-calc-proposal.png")
   assert not (project/"calc.html").exists()
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   send("Utwórz kalkulator HTML w pliku calc.html","już istnieje","tool052-existing-held.png")
   send("Utwórz konwerter długości HTML w pliku length.html","Zatwierdź zapis","tool052-length-proposal.png")
   assert not (project/"length.html").exists()
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   local=browser.new_page(viewport={'width':480,'height':920});external=[]
   local.on("request",lambda req:external.append(req.url) if req.url.startswith(("http:","https:")) else None)
   local.goto((project/"calc.html").as_uri())
   for a,b,op,expected in [("2","3","+","5"),("2","3","-","-1"),("-2","3","*","-6"),("9","3","/","3"),("8","0","/","Nie można dzielić przez zero."),("","0","+","Podaj poprawne liczby.")]:
    local.locator("#a").fill(a);local.locator("#b").fill(b);local.locator("#op").select_option(op);local.locator("#go").click();expect(local.locator("#result")).to_have_text(expected)
   local.screenshot(path=str(ROOT/"tool052-calc-result.png"))
   local.goto((project/"length.html").as_uri())
   for a,f,t,expected in [("1.5","m","cm","150 cm"),("2000","mm","m","2 m"),("2","km","cm","200000 cm")]:
    local.locator("#a").fill(a);local.locator("#from").select_option(f);local.locator("#to").select_option(t);local.locator("#go").click();expect(local.locator("#result")).to_have_text(expected)
   assert not external,external
   local.screenshot(path=str(ROOT/"tool052-length-result.png"));local.close()
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: explicit sample pass/fail without execution; new HTML saved only with approval, existing held, real browser calculator and converter tests and no external network.",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
