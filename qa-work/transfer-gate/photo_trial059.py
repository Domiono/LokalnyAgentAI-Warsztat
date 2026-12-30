"""Verify the existing photo handoff using only a synthetic still life and a disposable project.

Android exports a recipe through the actual system picker. A separate Windows
test checks the file and drives the existing CPU adapter. Model and image stay
in the temporary runner, with only numerical evidence in CI. No installer.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time

PROMPT = "Zrob zdjecie red enamel teapot on dark wooden table near a window natural soft light product photograph"
REQUEST = PROMPT.replace("Zrob ", "Zrob lokalnie ") + ", ziarno 17"
EXPECTED = {"prompt": PROMPT, "seed": 17, "width": 512, "height": 512, "steps": 4}
ROOT = Path(__file__).resolve().parents[2]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def export():
    support = runpy.run_path(str(Path(__file__).with_name("transfer-pbr-android.py")))
    from android_controls import OUT, adb, capture, send_text, tap, wait_for
    if not adb("get-serialno").startswith(b"emulator-") or adb("shell", "getprop", "ro.kernel.qemu").strip() != b"1":
        raise RuntimeError("Only a disposable Android emulator is supported")
    assert (OUT / "material-pbr.sha256").is_file() and not support["locate"]("photo.json")
    send_text(REQUEST)
    support["reveal"]("Ziarno 17. Nie wysłałem danych")
    tap(support["reveal"]("Zapisz opis obrazu (JSON)", button=True))
    tap(wait_for(support["dialog_save"], timeout=70))
    wait_for(lambda root: any(n.get("package")==support["PACKAGE"] and
                              "Zapisano i sprawdzono opis obrazu." in n.get("text", "")
                              for n in root.iter("node")), timeout=75)
    raw = support["read_document"]("photo.json")
    assert len(raw) < 8192 and json.loads(raw) == EXPECTED
    with (OUT / "photo.json").open("xb") as f:
        f.write(raw)
    (OUT / "photo.sha256").write_text(digest(raw)+"\n", encoding="ascii")
    capture("photo-saved")
    print("PASS Android photo.json chat, system export and readback", len(raw), digest(raw), flush=True)


def trial(source):
    from playwright.sync_api import sync_playwright, expect
    sys.path.insert(0,str(ROOT / "bob-python"))
    from photo_jobs import verify_model
    engine = Path(os.environ["BOB_TRIAL_ENGINE"]).resolve(strict=True)
    model = verify_model(os.environ["BOB_TRIAL_MODEL"])
    raw = (source / "photo.json").read_bytes()
    assert digest(raw)==(source / "photo.sha256").read_text(encoding="ascii").strip()
    assert len(raw) < 8192 and json.loads(raw)==EXPECTED
    print("PASS recipe and model verified, recipe digest", digest(raw), flush=True)
    with tempfile.TemporaryDirectory(prefix="bob-photo-qa-") as work:
        home=Path(work)
        project=home/"project"
        project.mkdir()
        (project/"photo.json").write_bytes(raw)
        env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","PASSWORD","API_KEY","SECRET"))}
        env.update(HOME=work,USERPROFILE=work,PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1")
        cmd=[sys.executable,"-c","import gui;gui.WindowsCredential.load=lambda self:None;gui.public_status=lambda:True;gui.main()",
             "--project",str(project),"--port","18095","--memory",str(home/"history.sqlite"),"--no-browser","--photo-only"]
        proc=subprocess.Popen(cmd,cwd=ROOT/"bob-python",env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                              text=True,encoding="utf-8")
        try:
            url=proc.stdout.readline().strip().split("adres: ",1)[1]
            assert url.startswith("http://127.0.0.1:")
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.environ.get("BOB_QA_BROWSER"),headless=True)
                page=browser.new_page(viewport={"width":480,"height":920})
                errors=[]
                page.on("pageerror",lambda e: errors.append(type(e).__name__))
                page.goto(url)
                expect.set_options(timeout=30000)
                page.locator("#chat-input").fill("Wczytaj opis obrazu z pliku photo.json")
                page.locator("#chat-send").click()
                last=page.locator("#chat-history .bubble").last
                expect(last).to_contain_text("Wczytałem lokalny opis obrazu")
                (project/"photo.json").unlink()
                page.goto("about:blank")
                page.goto(url)
                last.get_by_role("button",name="Wypełnij formularz SD-Turbo").click()
                expect(page.locator("#photo-task")).to_have_value(PROMPT)
                expect(page.locator("#photo-seed")).to_have_value("17")
                page.locator("#photo-engine").fill(str(engine))
                page.locator("#photo-model").fill(str(model))
                page.locator("#photo-plan").click()
                result=page.locator("#photo-result")
                expect(result).to_contain_text("job_id")
                recipe,=(home/"LocalAgent"/"photo-jobs").glob("*/photo.json")
                assert json.loads(recipe.read_bytes())==EXPECTED
                image=recipe.parent/"image.png"
                render=page.locator("#photo-render")
                page.once("dialog",lambda d:d.dismiss())
                render.click()
                assert not image.exists() and not (recipe.parent/"image.log").exists()
                expect(render).to_be_enabled()
                print("PASS local import, reload, exact seed and no rendering on decline",flush=True)
                start=time.monotonic()
                page.once("dialog",lambda d:d.accept())
                render.click()
                page.wait_for_function("""() => document.querySelector('#photo-image').naturalWidth > 0 ||
                    document.body.innerText.includes('Nie potwierdziłem wyniku generatora.')""",timeout=510000)
                if not image.exists():
                    message=result.inner_text()
                    for text in ("Za mało wolnego RAM","Błąd generatora","nie zakończył","zmienił się"):
                        if text in message:
                            raise RuntimeError(text)
                    raise RuntimeError("No verified output from sd-cli")
                element=page.locator("#photo-image")
                expect(element).to_be_visible()
                expect(render).to_be_disabled()
                data=element.get_attribute("src")
                assert data.startswith("data:image/png;base64,")
                png=image.read_bytes()
                assert base64.b64decode(data.split(",",1)[1],validate=True)==png
                report=json.loads((image.parent/"report.json").read_bytes())
                assert report["dimensions"]==[512,512] and report["seed"]==17 and report["steps"]==4
                assert report["sha256"]==digest(png)
                colors=element.evaluate("""async img => {
                    await img.decode();
                    if (img.naturalWidth!==512 || img.naturalHeight!==512) return 0;
                    const c=document.createElement('canvas');c.width=c.height=512;
                    const ctx=c.getContext('2d');ctx.drawImage(img,0,0);
                    const d=ctx.getImageData(0,0,512,512).data;let colors=new Set();
                    for(let i=0;i<d.length;i+=4) colors.add((d[i]<<16)+(d[i+1]<<8)+d[i+2]);
                    return colors.size;
                }""")
                assert colors > 1000 and not errors
                print("PASS SD-Turbo CPU render, PNG and visible 512x512 preview",len(png),"bytes",
                      colors,"RGB colors",digest(png),"seconds",round(time.monotonic()-start,3),flush=True)
                browser.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--android",action="store_true")
    mode.add_argument("--desktop",type=Path)
    opt=cli.parse_args()
    export() if opt.android else trial(opt.desktop)
