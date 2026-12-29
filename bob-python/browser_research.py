import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as d:
 p=subprocess.Popen([sys.executable,'-c',script,'--project',d,'--port','18080','--memory',str(Path(d)/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':d})
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"),headless=True,args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':480,'height':920});page.goto(url)
   errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   expect.set_options(timeout=150000)
   for i,question in enumerate(["Powiedz mi coś o Godot documentation","Co to jest fotosynteza?"]):
    count=page.locator('#chat-history .bubble').count()
    page.locator('#chat-input').fill(question);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(count+2)
    expect(page.locator('#chat-send')).to_be_enabled()
    ans=page.locator('#chat-history .bubble').last; t=ans.inner_text()
    page.screenshot(path=str(ROOT/f'research-{i}.png'))
    if "Sprawdziłem publiczne strony" in t:
     assert ans.locator('button').count()>=1 and "Znalezione fragmenty" in t,t
     print(f"PASS actual natural request, automatic source read: {question}\n{t}",flush=True)
     break
    assert "Nie będę zgadywać" in t or "Nie potwierdzam odpowiedzi" in t,t
    print("LIMIT honest unavailable response: "+t,flush=True)
   else:raise AssertionError("No actual source successful for either public question")
   assert not errors,errors
   browser.close()
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
