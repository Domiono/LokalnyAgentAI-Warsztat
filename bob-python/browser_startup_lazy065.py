"""Actual launcher + Chromium; simulated RAM shortage, real process lifecycle."""
import os,shutil,subprocess,sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import subprocess,sys
from pathlib import Path
import gui,launch,managed_engine
from engine_lazy_fixture065 import Client
root=Path(sys.argv[1]);project=root/"project";project.mkdir()
exe=root/"fixture.exe";exe.write_bytes(b"fixture")
weights=root/"bielik-15b-chat.gguf";weights.write_bytes(b"fixture")
launched=[]
class SyntheticManager(managed_engine.ManagedEngine):
    def __init__(self,*args,**kwargs):
        def spawn(command,**options):
            p=subprocess.Popen([sys.executable,"-c","import time; time.sleep(120)"],**options)
            launched.append(p);return p
        super().__init__(*args,**kwargs,ram=lambda:6*1024**3 if (root/"free").exists() else 512*1024**2,spawn=spawn,health=lambda p,k:True,client=lambda p:Client(),logdir=root)
managed_engine.ManagedEngine=SyntheticManager
gui.public_status=lambda:True
gui.webbrowser.open=lambda url:None
sys.argv=["launch.py","--gui","--engine",str(exe),"--model",str(weights),"--project",str(project)]
launch.main()
assert len(launched)==1 and launched[0].poll() is not None
print("PASS: real launcher resumed after low RAM, 1 later process start then exited.",flush=True)
'''
with tempfile.TemporaryDirectory() as td:
    d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
    p=subprocess.Popen([sys.executable,"-c",SERVER,td],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding="utf-8",text=True,env=env)
    try:
        assert "Model rozmowy uruchomi się na żądanie" in p.stdout.readline()
        url=p.stdout.readline().strip().split("adres: ",1)[1]
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
            page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url)
            expect.set_options(timeout=60000)
            def send(text,result,name,status=False):
                page.locator("#chat-input").fill(text);page.locator("#chat-send").click()
                expect(page.locator("#chat-progress") if status else page.locator("#chat-history .bubble").last).to_contain_text(result)
                expect(page.locator("#chat-send")).to_be_enabled()
                page.screenshot(path=str(ROOT/name))
            send("Czy działa model?","uruchomię automatycznie","startlazy065-idle.png")
            send("Przelicz 200 bar na MPa","200 bar = 20 MPa","startlazy065-offline.png")
            send("Cześć co słychać?","RAM-u","startlazy065-low.png",True)
            expect(page.locator("#chat-input")).to_have_value("Cześć co słychać?")
            send("Przelicz 200 bar na MPa","200 bar = 20 MPa","startlazy065-recovery.png")
            (d/"free").touch()
            send("Cześć co słychać?","QA odpowiedź rozmowy","startlazy065-answer.png")
            page.locator("#tools-toggle").click();page.locator("#close").click()
            expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
        out,err=p.communicate(timeout=20)
        assert p.returncode==0 and "PASS: real launcher resumed" in out,(p.returncode,out,err)
        print(out.strip());print("PASS Windows UI: low RAM startup, preserved draft, offline commands and real child process resume")
    finally:
        if p.poll() is None:p.terminate();p.wait(timeout=10)
