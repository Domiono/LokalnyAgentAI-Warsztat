"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from assetrepair_fixture061 import FILES,EXPECTED,SCRIPT
 for name,content in FILES.items():
  f=d/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(content)
 scene=d/"missing.tscn";SCENE=b'[gd_scene format=3]\n[ext_resource type="Texture2D" path="res://old/other.png" id="1_other"]\n[node name="QA" type="Node"]\n';scene.write_bytes(SCENE)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send("Sprawdź brakujące zasoby Godot","Audyt jawnych brakujących zasobów Godot: 2.","autoaudit061-read.png")
   send("Znajdź i napraw brakujące zasoby Godot","Nie przygotowałem poprawki","autoaudit061-multiple.png")
   assert (d/"controller.gd").read_bytes()==SCRIPT
   scene.unlink()
   send("Znajdź i napraw brakujące zasoby Godot","Sam znalazłem i przygotowałem zmianę","autoaudit061-proposal.png")
   assert (d/"controller.gd").read_bytes()==SCRIPT
   scene.write_bytes(SCENE)
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("body")).to_contain_text("Ścieżki zasobu zmieniły się po przygotowaniu poprawki")
   assert (d/"controller.gd").read_bytes()==SCRIPT
   page.screenshot(path=str(ROOT/"autoaudit061-stale.png"))
   scene.unlink()
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Ponownie odczytałem plik")
   assert (d/"controller.gd").read_bytes()==EXPECTED and (d/"other.gd").read_bytes()==FILES["other.gd"]
   (ROOT/"controller-verified.gd").write_bytes((d/"controller.gd").read_bytes())
   page.screenshot(path=str(ROOT/"autoaudit061-saved.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: whole bounded missing asset audit, multiple and newly added missing scene held, one repair verified, approval byte-exact CRLF preservation")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
