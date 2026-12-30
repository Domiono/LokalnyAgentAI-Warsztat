"""Actual Windows chat imports the Android-exported data and approves a local Blender render."""
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import unquote
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[2]/"bob-python"
def main():
    source=Path(os.environ["BOB_QA_RECIPE"]).resolve()
    expected=Path(os.environ["BOB_QA_RECIPE_SHA"]).read_text(encoding="ascii").strip()
    raw=source.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==expected and len(raw)<=65536
    original=json.loads(raw);assert original["name"]=="bench"
    engine=Path(os.environ["BOB_QA_BLENDER"]).resolve()
    out=Path(os.environ["BOB_QA_TRANSFER_OUTPUT"]).resolve();out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bob-ui-transfer-") as directory:
        root=Path(directory);project=root/"project";project.mkdir()
        (project/"recipe.json").write_bytes(raw)
        (project/"malformed.json").write_bytes(b'{"name":"bench","name":"wrong"}')
        env=dict(os.environ,HOME=directory,USERPROFILE=directory,PYTHONUTF8="1")
        cmd=[sys.executable,"-c","import gui;gui.WindowsCredential.load=lambda self:None;gui.public_status=lambda:True;gui.main()","--project",str(project),"--port","18085","--memory",str(root/"history.sqlite"),"--no-browser","--photo-only"]
        proc=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding="utf-8")
        try:
            url=proc.stdout.readline().strip().split("adres: ",1)[1]
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.environ.get("BOB_QA_BROWSER"),headless=True)
                page=browser.new_page(viewport={"width":820,"height":920},accept_downloads=True)
                page.goto(url);expect.set_options(timeout=30000)
                send=page.locator("#chat-send");last=page.locator("#chat-history .bubble").last
                def ask(text,expected_text):
                    page.locator("#chat-input").fill(text);send.click();expect(last).to_contain_text(expected_text);expect(send).to_be_enabled()
                def no_output():
                    assert not list(root.glob("LocalAgent/creative-jobs/*/output")), "unapproved render occurred"
                ask("Wczytaj receptę 3D z pliku malformed.json","Nie wczytałem recepty 3D");no_output()
                page.screenshot(path=str(out/"invalid-recipe.png"))
                ask("Wczytaj receptę 3D z pliku recipe.json","Wczytałem lokalną receptę 3D")
                expect(last.get_by_text("Zapisz receptę 3D (JSON)",exact=True)).to_be_visible()
                data=last.get_by_text("Zapisz receptę 3D (JSON)",exact=True).get_attribute("href")
                assert json.loads(unquote(data.split(",",1)[1]))==original
                assert (project/"recipe.json").read_bytes()==raw
                no_output();page.screenshot(path=str(out/"windows-import.png"))
                last.get_by_role("button",name="Wyrenderuj lokalnie").click()
                expect(last).to_contain_text("Podaj ścieżkę")
                last.get_by_label("Ścieżka do zaufanego Blendera").fill(str(engine))
                page.once("dialog",lambda dialog:dialog.dismiss())
                last.get_by_role("button",name="Wyrenderuj lokalnie").click();no_output()
                page.screenshot(path=str(out/"windows-cancel.png"))
                page.once("dialog",lambda dialog:dialog.accept())
                last.get_by_role("button",name="Wyrenderuj lokalnie").click()
                expect(last).to_contain_text("Blender utworzył model lokalnie",timeout=250000)
                expect(last.locator("img")).to_be_visible();expect(send).to_be_enabled()
                page.screenshot(path=str(out/"windows-render.png"))
                with page.expect_download() as downloading:
                    last.get_by_text("Zapisz pliki (ZIP)",exact=True).click()
                downloading.value.save_as(out/"model.zip")
                assert (project/"recipe.json").read_bytes()==raw
                assert len(list(root.glob("LocalAgent/creative-jobs/*/output/report.json")))==1
                browser.close()
            (out/"recipe.json").write_bytes(raw)
            (out/"recipe.sha256").write_text(expected+"\n",encoding="ascii")
            print("PASS: actual Windows chat imports exact Android recipe, malformed held, cancel does not render, approved local Blender archive actually downloaded")
        finally:
            if proc.poll() is None:proc.terminate();proc.wait(timeout=20)
if __name__=="__main__": main()
