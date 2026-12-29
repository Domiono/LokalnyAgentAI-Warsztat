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
   send("Utwórz prostą listę zadań HTML w pliku todo.html","Zatwierdź zapis","todo053-proposal.png")
   assert not (project/"todo.html").exists()
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   raw=(project/"todo.html").read_bytes()
   import hashlib
   assert hashlib.sha256(raw).hexdigest()=="edc9bb4cca3f588f25d50801820bfdea472920a8a18fdb7a62268395fc5f9c8e"
   send("Utwórz listę zadań HTML w pliku todo.html","już istnieje","todo053-held.png");assert (project/"todo.html").read_bytes()==raw
   local=browser.new_page(viewport={'width':480,'height':920});external=[]
   local.on("request",lambda req:external.append(req.url) if req.url.startswith(("http:","https:")) else None)
   local.goto((project/"todo.html").as_uri())
   for v in ("Zadanie pierwsze","<img src=https://example.net/trap>"):
    local.locator("#entry").fill(v);local.get_by_role("button",name="Dodaj").click()
   expect(local.locator("#summary")).to_have_text("Pozostało: 2 / 2")
   assert local.locator("#tasks img").count()==0
   local.get_by_role("checkbox").first.check();expect(local.locator("#summary")).to_have_text("Pozostało: 1 / 2")
   expect(local.locator("#storage")).to_have_text("Zapisano lokalnie w przeglądarce.")
   local.reload();expect(local.locator("#summary")).to_have_text("Pozostało: 1 / 2");expect(local.get_by_role("checkbox").first).to_be_checked()
   local.get_by_role("button",name="Usuń").last.click();expect(local.locator("#summary")).to_have_text("Pozostało: 0 / 1")
   local.reload();expect(local.locator("#summary")).to_have_text("Pozostało: 0 / 1")
   assert not external,external
   local.screenshot(path=str(ROOT/"todo053-result.png"));local.close()
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: offline task list saved only after approval, existing held, real local task CRUD, completed persistence, text-only untrusted data, no network.",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
