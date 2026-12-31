"""Actual GUI through Chromium; disposable real child processes, synthetic inference.
Run on the Windows CI runner with Playwright, no GGUF download or network.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

ROOT=Path(__file__).resolve().parent
SERVER=r'''
import sys
from pathlib import Path
import gui
from engine_lazy_fixture065 import Fixture
gui.public_status=lambda:True
with Fixture(sys.argv[1]) as f:
    send=f.state.chat.send
    def observe(text,*args,**kwargs):
        result=send(text,*args,**kwargs)
        if text.startswith(("Popraw plik qa_source.py","Przelicz 200")):f.coding_done()
        elif text.startswith("Cześć co słychać"):f.resumed()
        return result
    f.state.chat.send=observe
    gui.serve(f.state,True)
    f.resumed()
print("PASS: actual child process lifetime, deferred conversation start, no model files downloaded",flush=True)
'''
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    env={**os.environ,"HOME":td,"USERPROFILE":td}
    p=subprocess.Popen([sys.executable,"-c",SERVER,td],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,text=True,encoding="utf-8")
    try:
        url=p.stdout.readline().strip().split("adres: ",1)[1]
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
            page=browser.new_page(viewport={"width":480,"height":920})
            page.on("dialog",lambda x:x.accept())
            page.goto(url)
            expect.set_options(timeout=60000)
            def send(text,result,name):
                page.locator("#chat-input").fill(text);page.locator("#chat-send").click()
                expect(page.locator("#chat-history .bubble").last).to_contain_text(result)
                expect(page.locator("#chat-send")).to_be_enabled()
                page.screenshot(path=str(ROOT/name))
            send("Popraw plik qa_source.py ustaw value na 5","Przygotowałem poprawkę","enginelazy065-review.png")
            send("Przelicz 200 bar na MPa","200 bar = 20 MPa","enginelazy065-offline.png")
            send("Cześć co słychać?","QA odpowiedź rozmowy","enginelazy065-resume.png")
            page.locator("#tools-toggle").click();page.locator("#close").click()
            expect(page.locator("body")).to_contain_text("Agent zakończony")
            browser.close()
        out,err=p.communicate(timeout=20)
        assert p.returncode==0 and "PASS: actual child process lifetime" in out,(p.returncode,out,err)
        print(out.strip())
        print("PASS Windows UI: staged patch unchanged, two process launches before offline review, lazy resume")
    finally:
        if p.poll() is None:p.terminate();p.wait(timeout=10)
