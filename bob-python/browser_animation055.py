"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={'good.tscn':'[gd_scene load_steps=4 format=3]\n\n[ext_resource type="Animation" path="res://other.tres" id="1"]\n[sub_resource type="Animation" id="Walk"]\nlength = 1.25\nloop_mode = 1\n[sub_resource type="Animation" id="Idle"]\n[sub_resource type="Resource" id="Other"]\nlength = 50\n[node name="Root" type="Node"]\n','bad.tscn':'[gd_scene load_steps=4 format=3]\n\n[ext_resource type="Animation" path="res://other.tres" id="1"]\n[sub_resource type="Animation" id="Walk"]\nlength = 1.25\nlength = 2\nloop_mode = 1\n[sub_resource type="Animation" id="Idle"]\n[sub_resource type="Resource" id="Other"]\nlength = 50\n[node name="Root" type="Node"]\n'}
 for name,content in files.items():(d/name).write_text(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Pokaż animacje w pliku good.tscn","Jawne lokalne zasoby Animation: 2.","animation055-good.png")
   body=last.inner_text();assert "Walk (wiersz 4): długość 1.25 s; tryb pętla" in body and "Idle (wiersz 7): długość brak deklaracji; tryb brak deklaracji" in body and "50 s" not in body
   send("Pokaż animacje w pliku bad.tscn","Nie potwierdziłem deklaracji Animation","animation055-held.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: Godot Animation resources explicit loop/duration, absent values explicit, duplicate held, unchanged files")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
