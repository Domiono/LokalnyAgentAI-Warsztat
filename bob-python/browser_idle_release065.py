"""Actual GUI + single-threaded idle ticks; synthetic clock and child, no model files."""
import os,shutil,subprocess,sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import sys
from pathlib import Path
import gui,idle_release065
from engine_lazy_fixture065 import Fixture
root=Path(sys.argv[1]);clock=root/"clock"
gui.public_status=lambda:True
original=idle_release065.IdleRelease
idle_release065.IdleRelease=lambda:original(clock=lambda:float(clock.read_text()),idle_seconds=180)
with Fixture(root) as f:
    gui.serve(f.state,True)
    assert len(f.launches)==2
    assert f.launches[0][1].poll() is not None
    assert f.launches[1][1].poll() is None
print("PASS: actual GUI idle tick released first process; offline review and lazy inference resumed once.",flush=True)
'''
with tempfile.TemporaryDirectory() as td:
    d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
    (d/"clock").write_text("0")
    def time_at(n):
        temp=d/"nextclock";temp.write_text(str(n));temp.replace(d/"clock")
    p=subprocess.Popen([sys.executable,"-c",SERVER,td],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding="utf-8",text=True,env=env)
    try:
        url=p.stdout.readline().strip().split("adres: ",1)[1]
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
            page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url)
            expect.set_options(timeout=60000)
            def send(text,result,name):
                page.locator("#chat-input").fill(text);page.locator("#chat-send").click()
                expect(page.locator("#chat-history .bubble").last).to_contain_text(result)
                expect(page.locator("#chat-send")).to_be_enabled()
                page.screenshot(path=str(ROOT/name))
            send("Czy działa model?","Model tekstowy działa lokalnie.","idlerelease065-start.png")
            time_at(179)
            send("Przelicz 200 bar na MPa","200 bar = 20 MPa","idlerelease065-offline.png")
            send("Czy działa model?","Model tekstowy działa lokalnie.","idlerelease065-before.png")
            time_at(180)
            page.wait_for_timeout(2000)
            send("Czy działa model?","Model tekstowy nie jest uruchomiony.","idlerelease065-released.png")
            send("Przelicz 200 bar na MPa","200 bar = 20 MPa","idlerelease065-still-offline.png")
            send("Cześć co słychać?","QA odpowiedź rozmowy","idlerelease065-resume.png")
            page.locator("#tools-toggle").click();page.locator("#close").click()
            expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
        out,err=p.communicate(timeout=20)
        assert p.returncode==0 and "PASS: actual GUI idle tick" in out,(p.returncode,out,err)
        print(out.strip());print("PASS Windows UI: automatic idle model release without terminating application")
    finally:
        if p.poll() is None:p.terminate();p.wait(timeout=10)
