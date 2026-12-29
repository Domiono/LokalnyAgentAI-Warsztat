"""Actual browser and durable private SQLite; no model, no real project."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script='import gui;gui.public_status=lambda:True;gui.main()'
source=b"extends RefCounted\r\n\r\nfunc step_clock(hour: float, delta: float, rate: float) -> float:\r\n    return hour + delta * rate\r\n"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();fixture=project/"weather_clock.gd";fixture.write_bytes(source)
 env={**os.environ,"HOME":td,"USERPROFILE":td};env.pop("LOCAL_AGENT_MODEL_MODE",None)
 def launch():
  p=subprocess.Popen([sys.executable,'-c',script,'--project',str(project),'--port','18080','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  return p,p.stdout.readline().strip().split("adres: ",1)[1]
 def close(page,p):
  page.locator("#tools-toggle").click();page.locator("#close").click()
  expect(page.locator("body")).to_contain_text("Agent zakończony")
  page.close();p.communicate(timeout=20);assert p.returncode==0
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
  errors=[];expect.set_options(timeout=60000)
  def page_for(url):
   page=browser.new_page(viewport={'width':480,'height':920});page.on("pageerror",lambda e:errors.append(str(e)));page.on("dialog",lambda dlg:dlg.accept());page.goto(url);return page
  def send(page,text,expected):
   page.locator('#chat-input').fill(text);page.locator('#chat-send').click()
   expect(page.locator('#chat-history .bubble').last).to_contain_text(expected);expect(page.locator('#chat-send')).to_be_enabled()
  p,url=launch()
  try:
   page=page_for(url)
   send(page,"Zegar po północy pokazuje 24, 25. Ma wracać do zakresu 0 do 24. Popraw kod, nic nie zapisuj.","bez uruchamiania modelu")
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   saved=fixture.read_bytes();assert b"fposmod" in saved and saved!=source
   close(page,p)
   p,url=launch();page=page_for(url)
   send(page,"Cofnij ostatnią poprawkę.","Przygotowałem cofnięcie");assert fixture.read_bytes()==saved
   page.screenshot(path=str(ROOT/"undo050-preview.png"))
   page.locator('#chat-local').get_by_role("button",name="Odrzuć",exact=True).click();assert fixture.read_bytes()==saved
   send(page,"Cofnij ostatnią poprawkę.","Przygotowałem cofnięcie");fixture.write_bytes(b"external")
   page.get_by_role("button",name="Cofnij poprawkę",exact=True).click()
   expect(page.locator('#status')).to_contain_text("Nie nadpiszę nowszej treści");assert fixture.read_bytes()==b"external"
   page.screenshot(path=str(ROOT/"undo050-external.png"))
   page.locator('#chat-local').get_by_role("button",name="Odrzuć",exact=True).click();fixture.write_bytes(saved)
   send(page,"Cofnij ostatnią poprawkę.","Przygotowałem cofnięcie");page.get_by_role("button",name="Cofnij poprawkę",exact=True).click()
   expect(page.locator('#chat-history .bubble').last).to_contain_text("Cofnięto poprawkę");assert fixture.read_bytes()==source
   page.screenshot(path=str(ROOT/"undo050-restored.png"))
   send(page,"Cofnij ostatnią poprawkę.","Nie ma potwierdzonej")
   close(page,p);assert not errors,errors
   print("PASS Windows actual browser: restart, cancel, external mutation refused, exact CRLF restoration after approval, one-time undo. No model used.",flush=True)
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
   browser.close()
