"""Check bounded media use in the real Chromium frontend, including ZIP data."""
import base64
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = ROOT / "bob-python"
sys.path.insert(0,str(DESKTOP))
sys.path.insert(0,str(DESKTOP/"tests"))
from agent import Memory, Workspace
from gui import State
from test_model_reopen054 import fixture


def run():
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        db = folder/"memory.sqlite"
        gui = State(Workspace(folder),Memory(db),None)
        png, model = fixture()
        try:
            for i in range(24):
                gui.chat.add("assistant","Model testowy "+str(i),png,None,model)
            queries=[]
            gui.chat.db.set_trace_callback(queries.append)
            assert len(gui.chat.history()) == 24
            assert len(queries) <= 3, len(queries)
        finally:
            gui.chat.db.close()
        env = {**os.environ,"HOME":td,"USERPROFILE":td,"PYTHONUTF8":"1"}
        child=subprocess.Popen(
            [sys.executable,"-c","import gui;gui.public_status=lambda:True;gui.main()",
             "--project",td,"--port","18176","--memory",str(db),"--no-browser","--photo-only"],
            cwd=DESKTOP,stdout=subprocess.PIPE,text=True,encoding="utf-8",env=env)
        try:
            url=child.stdout.readline().strip().split("adres: ",1)[1]
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True)
                page=browser.new_page(viewport={"width":460,"height":860})
                page.on("dialog",lambda dialog:dialog.accept())
                requests=[]
                page.on("request",lambda req:requests.append(req.url) if req.url.endswith("/chat_media") else None)
                page.goto(url)
                images=page.locator("#chat-history img")
                expect(images).to_have_count(4)
                assert len(requests)==4, requests
                for index in range(10):
                    bubble=page.locator("#chat-history .bubble").nth(index)
                    bubble.get_by_text("Pokaż podgląd",exact=True).click()
                    expect(bubble.locator("img")).to_have_attribute("src","data:image/png;base64,"+base64.b64encode(png).decode())
                    expect(bubble.get_by_text("Zapisz pliki (ZIP)",exact=True)).to_have_attribute(
                        "href","data:application/zip;base64,"+base64.b64encode(model).decode())
                    expect(images).to_have_count(4)
                    assert page.evaluate("previewCache.size<=4 && openPreviews.size<=4")
                page.evaluate("""() => {
                    rememberPreview(500,{data:'A'.repeat(5*1024*1024)});
                    rememberPreview(501,{data:'B'.repeat(5*1024*1024)});
                }""")
                assert page.evaluate("previewCache.has(501) && !previewCache.has(500)")
                page.locator("#tools-toggle").click()
                page.locator("#chat-clear").click()
                expect(images).to_have_count(0)
                assert page.evaluate("previewCache.size===0 && openPreviews.size===0")
                page.locator("#close").click()
                expect(page.locator("body")).to_contain_text("Agent zakończony")
                browser.close()
            child.communicate(timeout=20)
            assert child.returncode==0
            print("PASS Chromium: 24 attachments, 4 initial requests, 10 reopens, intact ZIP and PNG, cache clear, 3 queries")
        finally:
            if child.poll() is None:
                child.terminate()
                child.wait(timeout=10)


if __name__=="__main__":
    run()
