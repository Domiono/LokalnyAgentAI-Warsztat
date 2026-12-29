"""Actual Chromium, synthetic local source and exact ZIP download, no model."""
import os,sys,subprocess,tempfile,shutil,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script='import gui;gui.public_status=lambda:True;gui.main()'
source=b"extends RefCounted\r\n\r\nfunc step_clock(hour: float, delta: float, rate: float) -> float:\r\n    return hour + delta * rate\r\n"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();fixture=project/"weather_clock.gd";fixture.write_bytes(source)
 bad=project/"settings.json";bad.write_text('{"a":1} trailing')
 blend=project/"camera_blend.gd";blend_src=b"extends RefCounted\nfunc step_blend(a: float,b: float,w: float) -> float:\n    return a + b * w\n";blend.write_bytes(blend_src)
 env={**os.environ,"HOME":td,"USERPROFILE":td};env.pop("LOCAL_AGENT_MODEL_MODE",None)
 def launch():
  p=subprocess.Popen([sys.executable,'-c',script,'--project',str(project),'--port','18080','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  return p,p.stdout.readline().strip().split("adres: ",1)[1]
 def close(page,p):
  page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");page.close();p.communicate(timeout=20);assert p.returncode==0
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
  expect.set_options(timeout=60000);errors=[]
  def open_page(url):
   page=browser.new_page(viewport={'width':480,'height':920},accept_downloads=True);page.on("pageerror",lambda e:errors.append(str(e)));page.on("dialog",lambda dlg:dlg.accept());page.goto(url);return page
  def send(page,text,expected):
   page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble').last).to_contain_text(expected);expect(page.locator('#chat-send')).to_be_enabled()
  p,url=launch()
  try:
   page=open_page(url)
   send(page,"Sprawdź składnię pliku settings.json","Błąd składni");assert bad.read_text()=='{"a":1} trailing';page.screenshot(path=str(ROOT/"batch051-static.png"))
   send(page,"Zegar po północy pokazuje 24, 25. Ma wracać do zakresu 0 do 24. Popraw kod, nic nie zapisuj.","bez uruchamiania modelu")
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   saved=fixture.read_bytes();assert b"fposmod" in saved
   send(page,"Pokaż historię zmian","zapisano: weather_clock.gd");page.screenshot(path=str(ROOT/"batch051-history-save.png"))
   close(page,p);p,url=launch();page=open_page(url)
   send(page,"Pokaż historię zmian","zapisano: weather_clock.gd")
   outside=b"# outside editor\n";fixture.write_bytes(outside)
   send(page,"Pobierz kopię ostatniej poprawki","oddzielną kopię")
   with page.expect_download() as info:page.get_by_role("link",name="Pobierz kopię odzyskiwania (ZIP)").click()
   download=info.value;download.save_as(d/"recovery.zip");assert fixture.read_bytes()==outside
   with zipfile.ZipFile(d/"recovery.zip") as z:assert z.read("oryginal.txt")==source and set(z.namelist())=={"oryginal.txt","DO-ODZYSKANIA.txt"}
   page.screenshot(path=str(ROOT/"batch051-recovery.png"));fixture.write_bytes(saved)
   send(page,"Cofnij ostatnią poprawkę","Przygotowałem cofnięcie");page.get_by_role("button",name="Cofnij poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Cofnięto poprawkę");assert fixture.read_bytes()==source
   send(page,"Pokaż historię zmian","cofnięto: weather_clock.gd");expect(page.locator('#chat-history .bubble').last).to_contain_text("zapisano: weather_clock.gd");page.screenshot(path=str(ROOT/"batch051-history-undo.png"))
   send(page,"Popraw liniową interpolację. Przy wadze 0 ma dać wartość bieżącą, przy wadze 1 docelową. Pokaż kod bez zapisu.","bez uruchamiania modelu")
   expect(page.locator("body")).to_contain_text("lerpf(a, b, w)");assert blend.read_bytes()==blend_src
   page.screenshot(path=str(ROOT/"batch051-linear-blend.png"))
   close(page,p);assert not errors,errors
   print("PASS actual Windows browser: strict JSON read-only, save/undo history survives restart, separate ZIP download with exact original after outside edit; no model, no overwriting.",flush=True)
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
   browser.close()
