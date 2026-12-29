"""Actual Windows UI checks a disposable Godot script's literal referenced assets."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir()
 src=b'extends "res://missing.gd"\nconst ICON = preload("res://icon.png")\nvar missing = load("res://missing.tscn")\nvar dynamic = load(path)\n# var ignored = preload("res://ignore.png")\nconst BAD = preload("res://../token.txt")\nconst UID = preload("uid://abc")\n'
 (project/'project.godot').write_text('config_version=5');(project/'icon.png').write_bytes(b"synthetic asset");(project/'main.gd').write_bytes(src)
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18082','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    assert "token.txt" not in last.inner_text() and "ignore.png" not in last.inner_text()
    page.screenshot(path=str(ROOT/name))
    assert (project/'main.gd').read_bytes()==src
   send("Sprawdź zależności w pliku main.gd","istnieje 1; brak 2; niepotwierdzone 2","scriptassets052-result.png")
   send("Sprawdź zasoby skryptu absent.gd","Nie udało się potwierdzić zasobów","scriptassets052-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: literal Godot resources exist/missing/UID/excluded; source unchanged, absent script held",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
