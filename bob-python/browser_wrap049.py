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
source="extends RefCounted\n\nfunc step_clock(hour: float, delta: float, rate: float) -> float:\n    return hour + delta * rate\n"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);fixture=d/"weather_clock.gd";fixture.write_text(source)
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
   ans=send("Zegar po północy pokazuje 24, 25. Ma wracać do zakresu 0 do 24. Popraw kod, nic nie zapisuj.",1)
   expect(ans).to_contain_text("bez uruchamiania modelu");expect(ans).to_contain_text("Wartość rośnie bez zawijania")
   page.screenshot(path=str(ROOT/"offline-proposal.png"))
   ans=send("Zegar po północy pokazuje 24, 25. Ma wracać do zakresu 0 do 24. Popraw kod, nic nie zapisuj.",2)
   expect(ans).to_contain_text("Najpierw zapisz lub odrzuć");page.screenshot(path=str(ROOT/"offline-pending.png"))
   ans=send("Co się zmieniło? Wyjaśnij krótko.",3)
   expect(ans).to_contain_text("Poprawka czeka pod rozmową na zapis");expect(ans).to_contain_text("fposmod")
   page.screenshot(path=str(ROOT/"offline-followup.png"))
   assert fixture.read_text()==source
   assert not errors,errors
   page.on("dialog",lambda dialog:dialog.accept())
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   expect(page.locator('#chat-history .bubble').last).to_contain_text("Nie uruchamiałem projektu")
   assert fixture.read_bytes()==source.replace("hour + delta * rate","fposmod(hour + delta * rate, 24.0)").encode()
   page.screenshot(path=str(ROOT/"offline-saved.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0,(stdout,stderr)
  assert fixture.read_bytes()==source.replace("hour + delta * rate","fposmod(hour + delta * rate, 24.0)").encode()
  print("PASS actual Windows Chromium: model-free exact source proposal and verified followup, original unchanged before consent; real verified write and chat receipt after consent. No model used.",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
