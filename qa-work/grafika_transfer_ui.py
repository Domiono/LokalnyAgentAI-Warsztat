"""Opt-in PC transfer using the two synthetic Android files produced by TestPbrTransfer059."""
from contextlib import closing
import hashlib
import io
import json
import os
import re
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile
from urllib.parse import unquote
import zipfile

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1] / "bob-python"
sys.path.insert(0, str(ROOT))
from material_jobs import generate, preset
from png_alpha056 import decode
from template_preset import parse


def example(root):
    """Match the Android test if no exported pair was supplied."""
    recipe = parse("Wymodeluj lokalnie drewniana lawke 130x55x83 cm")
    material = preset("wood", 256, 17)
    material.update(color=[0x96/255, 0x75/255, 0x50/255], roughness=.65, scale=4)
    output = root / "synthetic"
    generate(material, output)
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
        for name in ("basecolor.png", "normal.png", "roughness.png", "height.png", "report.json"):
            z.write(output/name, name)
    return json.dumps(recipe).encode(), stream.getvalue()


def check_maps(package, material, private_marker):
    with zipfile.ZipFile(io.BytesIO(package)) as result, zipfile.ZipFile(io.BytesIO(material)) as source:
        report = json.loads(result.read("report.json"))
        n = json.loads(source.read("report.json"))["recipe"]["resolution"]
        assert report["dimensions_m"] == [1.3, .55, .83]
        assert report["pbr"] == {"kind": "wood", "resolution": n}
        data = result.read("model.glb")
        length, = struct.unpack_from("<I", data, 12)
        doc = json.loads(data[20:20+length])
        first = next(m for m in doc["materials"] if m["name"] == "primary")
        for channel, field in (("basecolor", "baseColorTexture"), ("normal", "normalTexture"),
                               ("orm", "metallicRoughnessTexture")):
            section = first if channel == "normal" else first["pbrMetallicRoughness"]
            index = doc["textures"][section[field]["index"]]["source"]
            view = doc["bufferViews"][doc["images"][index]["bufferView"]]
            start = length + 28 + view.get("byteOffset", 0)
            embedded = data[start:start+view["byteLength"]]
            original = source.read(("roughness" if channel == "orm" else channel)+".png")
            width, height, count, pixels, _, _ = decode(original)
            assert width == height == n
            for raw in (embedded, result.read("primary_"+channel+".png")):
                w, h, channels, values, _, _ = decode(raw)
                assert w == h == n and channels in (3, 4)
                if channel == "orm":
                    assert count == 1 and values[1::channels] == pixels
                    assert set(values[::channels]) == {255} and set(values[2::channels]) == {0}
                else:
                    assert count == 3 and all(values[i::channels] == pixels[i::count] for i in range(3))
        for name in result.namelist():
            assert private_marker not in result.read(name), name


def renderer_status(root):
    """Report only fixed stage names and exception classes, never filenames or log text."""
    logs = list(root.glob("LocalAgent/creative-jobs/*/blender.log"))
    if not logs:
        return "before_log"
    with logs[-1].open("rb") as stream:
        raw = stream.read(1024*1024).decode("utf-8", "ignore")
    stages = re.findall(r"(?m)^BOB_PBR_STAGE ((?:load|pack)_(?:basecolor|normal|orm)|export|blend|render)\r?$", raw)
    errors = re.findall(r"(?m)^(FileNotFoundError|RuntimeError|PermissionError|OSError|AttributeError|TypeError|ValueError|ImportError):", raw)
    return (stages[-1] if stages else "startup")+" "+(errors[-1] if errors else "unclassified")


def await_render(page, last, root):
    try:
        page.wait_for_function("""() => {
            const bubble = [...document.querySelectorAll('#chat-history .bubble')].pop();
            if (!bubble) return false;
            if (bubble.textContent.includes('Blender utworzył model lokalnie')) return true;
            const note = bubble.querySelector('.notice[role="status"]');
            return !!note && !!note.textContent.trim() && !note.textContent.startsWith('Blender buduje');
        }""", timeout=250000)
        ok = "Blender utworzył model lokalnie" in last.text_content()
    except Exception:
        ok = False
    if not ok:
        raise AssertionError("Local Blender PBR stage "+renderer_status(root)) from None


def main():
    engine = os.environ["BOB_QA_BLENDER"]
    assert Path(engine).is_file()
    with tempfile.TemporaryDirectory(prefix="bob-ui-transfer-") as directory:
        root = Path(directory)
        project = root / "project"
        project.mkdir()
        if len(sys.argv) > 1:
            pair = Path(sys.argv[1])
            recipe = (pair / "recipe.json").read_bytes()
            material = (pair / "Material-PBR.zip").read_bytes()
        else:
            recipe, material = example(root)
        print("Recipe", len(recipe), "bytes SHA256", hashlib.sha256(recipe).hexdigest(),
              "ZIP", len(material), "bytes", flush=True)
        model = project / "recipe.json"
        maps = project / "Material-PBR.zip"
        model.write_bytes(recipe)
        maps.write_bytes(material)
        db = root / "history.sqlite"
        env = dict(os.environ, HOME=directory, USERPROFILE=directory, PYTHONUTF8="1")
        cmd = [sys.executable, "-c", "import gui;gui.WindowsCredential.load=lambda self:None;gui.public_status=lambda:True;gui.main()",
               "--project", str(project), "--port", "18087", "--memory", str(db),
               "--no-browser", "--photo-only"]
        with subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True, encoding="utf-8") as proc:
            try:
                url = proc.stdout.readline().strip().split("adres: ", 1)[1]
                with sync_playwright() as pw:
                    browser = pw.chromium.launch(executable_path=os.environ.get("BOB_QA_BROWSER"), headless=True)
                    page = browser.new_page(viewport={"width": 460, "height": 900})
                    errors = []
                    page.on("pageerror", lambda e: errors.append(type(e).__name__))
                    page.goto(url)
                    expect.set_options(timeout=60000)
                    field, send = page.locator("#chat-input"), page.locator("#chat-send")
                    last = page.locator("#chat-history .bubble").last

                    def ask(command, expected):
                        field.fill(command)
                        send.click()
                        expect(last).to_contain_text(expected)
                        expect(send).to_be_enabled()

                    ask("Wczytaj receptę 3D z pliku recipe.json", "Wczytałem lokalną receptę 3D")
                    start = "Przygotuj render szkicu 3D z PBR z pliku "
                    ask(start+"brak.zip", "Nie potwierdziłem czterech map PBR")
                    ask(start+"Material-PBR.zip", "Przygotowałem lokalny wariant 3D z materiałem PBR „drewno”")
                    link = last.get_by_text("Zapisz receptę 3D (JSON)", exact=True)
                    expect(link).to_be_visible()
                    expect(last.locator("img")).to_be_visible()
                    assert json.loads(unquote(link.get_attribute("href").split(",", 1)[1])) == json.loads(recipe)
                    assert model.read_bytes() == recipe and maps.read_bytes() == material
                    assert not list(root.glob("LocalAgent/creative-jobs/*/output"))
                    model.unlink()
                    maps.unlink()
                    page.goto("about:blank")
                    page.goto(url)
                    button = last.get_by_role("button", name="Wyrenderuj lokalnie")
                    expect(button).to_be_visible()
                    last.get_by_label("Ścieżka do zaufanego Blendera").fill(engine)
                    page.once("dialog", lambda dialog: dialog.dismiss())
                    button.click()
                    assert not list(root.glob("LocalAgent/creative-jobs/*/output"))
                    page.once("dialog", lambda dialog: dialog.accept())
                    button.click()
                    await_render(page, last, root)
                    expect(last).to_contain_text("Blender utworzył model lokalnie", timeout=250000)
                    expect(last.get_by_text("Zapisz pliki (ZIP)", exact=True)).to_be_visible()
                    expect(last.locator("img")).to_be_visible()
                    expect(send).to_be_enabled()
                    ask("Pokaż ostatni model 3D", "Nie zlecam ponownie")
                    with closing(sqlite3.connect(db)) as con:
                        blobs = con.execute("SELECT archive FROM chat_media WHERE archive IS NOT NULL").fetchall()
                    assert len(blobs) == 1
                    check_maps(blobs[0][0], material, root.name.encode())
                    assert len(list(root.glob("LocalAgent/creative-jobs/*/output"))) == 1
                    assert not errors and not list(project.iterdir())
                    page.once("dialog", lambda dialog: dialog.accept())
                    page.locator("#tools-toggle").click()
                    page.locator("#close").click()
                    expect(page.locator("body")).to_contain_text("Agent zakończony")
                    browser.close()
                proc.communicate(timeout=20)
                assert proc.returncode == 0
                print("PASS: recipe + PBR ZIP, missing file, immutable snapshot, reload, cancel, real render, embedded pixels, reopen")
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait(timeout=10)


if __name__ == "__main__":
    main()
