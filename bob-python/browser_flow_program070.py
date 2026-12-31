"""QA-only actual Chromium UI against authenticated saved generated source.
No web-serving dependency, user data or installation; native APK separately tested."""
import hashlib,io,json,os,tempfile,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from agent import Memory,Workspace
from gui import State
from program_pilot070 import ProgramPilot070,Hold
from flow_program_fixture070 import TRIP
import flow_program070 as program
from docx_program069 import toolchain_status

class NoModel:
    def complete(self,*args):raise AssertionError("no model")
def held(fn):
    try:fn()
    except Hold:return
    raise AssertionError("expected hold")
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    out=Path(os.environ["BOB_FLOW_BROWSER_OUT"]).resolve();out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bob-flow-browser070-") as dirname:
        temp=Path(dirname);project=temp/"project";project.mkdir();(project/"original.txt").write_bytes(b"untouched")
        db=temp/"chat.sqlite";key=os.urandom(32)
        memory=Memory(str(db))
        try:
            state=State(Workspace(project),memory,NoModel())
            pilot=ProgramPilot070(state,key,enabled=True)
            advisory=pilot.prepare("Program do wydatków wyjazdu: osoby, jedzenie, przejazd, zapas i budżet.",TRIP,explicit_event=True)
            review=pilot.select(advisory["token"],TRIP,explicit_selection=True)
            assert review["status"]=="awaiting_approval"
            assert state.chat.history()[-1]["role"]=="user" and review["saved"] is False
            kept=pilot.keep(review["token"],review["source_sha"],explicit_keep=True)
            source=pilot.saved_source(kept["id"],explicit_event=True)
            assert source==program.source_archive(TRIP)
            history=state.chat.history();memory.db.close();memory=Memory(str(db))
            state=State(Workspace(project),memory,NoModel())
            pilot=ProgramPilot070(state,key,enabled=True)
            assert state.chat.history()==history
            held(lambda:pilot.keep(review["token"],review["source_sha"],explicit_keep=True))
            held(lambda:pilot.saved_source(kept["id"]))
            source=pilot.saved_source(kept["id"],explicit_event=True)
            assert source==program.source_archive(TRIP)
            with zipfile.ZipFile(io.BytesIO(source)) as z:
                pagefile=temp/"app.html";pagefile.write_bytes(z.read("assets/app.html"))
            seen=[];errors=[]
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True)
                try:
                    context=browser.new_context(offline=True,viewport={"width":1000,"height":920})
                    page=context.new_page()
                    page.on("request",lambda req:seen.append(req.url.split(":",1)[0]))
                    page.on("pageerror",lambda error:errors.append(str(error)))
                    page.goto(pagefile.as_uri())
                    expect(page.get_by_role("heading",name="Plan wydatków wyjazdu")).to_be_visible()
                    for name,value in [("Osoby","4"),("Jedzenie na osobę","35.5"),("Przejazd razem","200"),("Zapas","20"),("Budżet","400")]:
                        field=page.get_by_role("textbox",name=name,exact=True);field.fill(value);expect(field).to_have_value(value)
                    page.get_by_role("button",name="Oblicz",exact=True).click()
                    expect(page.locator("#result")).to_have_text("Jedzenie: 142Razem: 362Pozostało: 38Ocena: W budżecie")
                    page.screenshot(path=str(out/"generated-app.png"),full_page=True)
                    page.get_by_role("textbox",name="Osoby",exact=True).fill("2.5")
                    page.get_by_role("button",name="Oblicz",exact=True).click()
                    expect(page.locator("#result")).to_have_text("Niepoprawna wartość: Osoby")
                    page.reload()
                    expect(page.locator("#result")).to_be_empty()
                    for field in page.get_by_role("textbox").all():expect(field).to_have_value("")
                    assert not errors,errors
                    assert set(seen)<= {"file"},seen
                finally:browser.close()
            assert toolchain_status(),"trusted Windows SDK required"
            result=pilot.build_saved(kept["id"],explicit_build=True)
            assert result["status"]=="apk_ready" and not result["installed"] and not result["device_tested"]
            apk=program.verified_apk(result["archive"],result["anchor"]);assert apk
            with zipfile.ZipFile(io.BytesIO(result["archive"])) as z:
                proof=json.loads(z.read("build-proof.json"));assert z.read("Bob-Flow-source.zip")==source
            assert proof["source_sha"]==sha(source) and proof["apk_sha"]==sha(apk)
            assert proof["test_key_ephemeral"] and proof["signature_verified"] and proof["permissions"]==[]
            (out/"build-proof.json").write_text(json.dumps(proof,indent=2,sort_keys=True),encoding="utf-8")
            (out/"source.sha256").write_text(sha(source)+"\n",encoding="ascii")
            assert {p.name:p.read_bytes() for p in project.iterdir()}=={"original.txt":b"untouched"}
            print("PASS actual State keep/restart + offline Chromium UI + exact source-derived signed SDK APK, original unchanged")
        finally:memory.db.close()
if __name__=="__main__":main()
