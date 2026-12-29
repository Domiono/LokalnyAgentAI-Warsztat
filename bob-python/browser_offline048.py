"""Actual Windows Chromium test using no model process at all."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script=r'''
import gui
gui.public_status=lambda:True
gui.main()
'''
source="def enabled(value):\n    return bool(value)\n"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);fixture=d/"settings.py";fixture.write_text(source)
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 env.pop("LOCAL_AGENT_MODEL_MODE",None)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18080','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   page.goto(url);expect.set_options(timeout=60000)
   def send(q,i):
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(i*2);expect(page.locator('#chat-send')).to_be_enabled()
    return page.locator('#chat-history .bubble').last
   ans=send("Błąd ustawień: tekst false włącza opcję zamiast ją wyłączać, tekst true ma ją włączać. Popraw to, nie zapisuj.",1)
   expect(ans).to_contain_text("bez uruchamiania modelu");expect(ans).to_contain_text("bool('false')")
   page.screenshot(path=str(ROOT/"offline-proposal.png"))
   ans=send("Błąd ustawień: tekst false włącza opcję zamiast ją wyłączać, tekst true ma ją włączać. Popraw to, nie zapisuj.",2)
   expect(ans).to_contain_text("Najpierw zapisz lub odrzuć");page.screenshot(path=str(ROOT/"offline-pending.png"))
   ans=send("Co się zmieniło? Wyjaśnij krótko.",3)
   expect(ans).to_contain_text("Poprawka czeka pod rozmową na zapis");expect(ans).to_contain_text("isinstance")
   page.screenshot(path=str(ROOT/"offline-followup.png"))
   assert fixture.read_text()==source
   assert not errors,errors
   page.on("dialog",lambda dialog:dialog.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0,(stdout,stderr)
  assert fixture.read_text()==source
  print("PASS actual Windows Chromium: model-free exact source proposal and verified followup, original unchanged. No model used.",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
