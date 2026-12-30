"""Run immediately after the unmodified android_transfer059.py in the same disposable emulator."""
import hashlib
import io
import json
from pathlib import Path
import re
import shlex
import struct
import sys
import time
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, str(Path.cwd() / "qa-work"))
from android_controls import OUT, adb, capture, dump, send_text, tap, wait_for


PACKAGE = "pl.localagent.ai.bob"
MATERIAL = "Material-PBR.zip"
CAPTION = "Przygotowałem lokalny wariant 3D z materiałem PBR „drewno” 256 × 256."
EXPORT = "Zapisz mapy PBR (ZIP)"
SAVED = "Zapisano i sprawdzono mapy PBR."
MAPS = ("basecolor.png", "normal.png", "roughness.png", "height.png")


def locate(name):
    lines = adb("shell", "find", "/sdcard/Download", "/sdcard/Documents", "-name", name).decode().splitlines()
    return [p.strip() for p in lines if p.startswith(("/sdcard/Download/", "/sdcard/Documents/"))]


def read_document(name):
    until = time.monotonic() + 15
    while True:
        matches = locate(name)
        if matches or time.monotonic() >= until:
            break
        time.sleep(1)
    assert len(matches) == 1 and Path(matches[0]).name == name, "Expected exactly one synthetic "+name
    return adb("exec-out", "cat", shlex.quote(matches[0]))


def original_recipe():
    # Keep the first script's originals and hash intact. Confirm again after exporting the new ZIP.
    raw = (OUT / "recipe.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == (OUT / "recipe.sha256").read_text(encoding="ascii").strip()
    doc = json.loads(raw)
    assert doc["name"] == "bench" and doc["materials"][0]["texture"] == "wood"
    assert read_document("recipe.json") == raw
    return raw


def bounds(node):
    return tuple(map(int, re.findall(r"-?\d+", node.get("bounds", ""))))


def find_text(root, expected, button=False):
    for item in reversed(list(root.iter("node"))):
        if item.get("package") != PACKAGE:
            continue
        label = item.get("text", "")
        if button:
            if (item.get("class") != "android.widget.Button" or item.get("enabled") != "true"
                    or label != expected):
                continue
        elif item.get("class") != "android.widget.TextView" or expected not in label:
            continue
        left, top, right, bottom = bounds(item)
        if right > left and bottom-top >= (44 if button else 1):
            return item
    return None


def reveal(expected, button=False):
    # Tall reply cards initially show the caption. The export control is further down.
    # Older app layouts can instead start at the bottom, so first scan up for captions.
    start = time.monotonic()
    limit = start + (45 if button else 90)
    swipes = 0
    while time.monotonic() < limit and swipes < 10:
        try:
            root = ET.fromstring(dump())
        except ET.ParseError:
            time.sleep(1)
            continue
        found = find_text(root, expected, button)
        if found is not None:
            return found
        scrolls = [n for n in root.iter("node") if n.get("package") == PACKAGE
                   and n.get("class") == "android.widget.ScrollView"]
        if not scrolls or (not button and time.monotonic()-start < 12):
            time.sleep(1)
            continue
        scroll = max(scrolls, key=lambda n: bounds(n)[3]-bounds(n)[1])
        left, top, right, bottom = bounds(scroll)
        height = bottom-top
        if height < 150:
            time.sleep(1)
            continue
        up, down = top + height//4, top + 3*height//4
        # Return to the newest card if a delayed render completed during the scan.
        toward_newer = (button and swipes < 6) or (not button and swipes >= 5)
        first, last = (down, up) if toward_newer else (up, down)
        x = str((left+right)//2)
        adb("shell", "input", "swipe", x, str(first), x, str(last), "800")
        swipes += 1
        time.sleep(.8)
    capture("pbr-missing-button" if button else "pbr-missing-caption")
    raise AssertionError("Missing chat UI: "+expected)


def dialog_save(root):
    return next((n for n in root.iter("node") if "documentsui" in n.get("package", "")
                 and n.get("enabled") == "true" and n.get("text", "").upper() in ("SAVE", "ZAPISZ")), None)


def check_maps(raw):
    assert 0 < len(raw) <= 3*1024*1024
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert sorted(z.namelist()) == sorted((*MAPS, "report.json"))
        for info in z.infolist():
            assert 0 < info.file_size <= (65536 if info.filename == "report.json" else 1024*1024)
        assert z.testzip() is None
        report = json.loads(z.read("report.json"))
        assert report["maps"] == list(MAPS)
        material = report["recipe"]
        assert material["kind"] == "wood" and material["resolution"] == 256
        assert material["scale"] == 4 and material["seed"] == 17
        for index, name in enumerate(MAPS):
            body = z.read(name)
            assert body.startswith(b"\x89PNG\r\n\x1a\n")
            assert struct.unpack_from(">IIBB", body, 16) == (256, 256, 8, 2 if index < 2 else 0)


def main():
    if not adb("get-serialno").startswith(b"emulator-"):
        raise RuntimeError("Run only on the synthetic emulator from android_transfer059.py")
    recipe = original_recipe()
    assert not locate(MATERIAL) and not (OUT / MATERIAL).exists()
    # Do not reopen the app, switch projects, modify its preferences or alter the saved JSON.
    wait_for(lambda root: any(n.get("package") == PACKAGE and n.get("class") == "android.widget.EditText"
                              for n in root.iter("node")), timeout=40)
    send_text("Zrob teksture PBR drewna 256 skala 4 ziarno 17")
    reveal("Wygenerowałem cztery mapy materiału PBR „drewno” 256×256.")
    capture("pbr-material")
    send_text("Przygotuj render szkicu 3D z PBR")
    reveal(CAPTION)
    capture("pbr-sketch")
    reveal(EXPORT, button=True)
    capture("pbr-export-control")
    tap(reveal(EXPORT, button=True))
    wait_for(dialog_save, timeout=70)
    capture("pbr-save-dialog")
    tap(wait_for(dialog_save, timeout=30))
    wait_for(lambda root: any(n.get("package") == PACKAGE and SAVED in n.get("text", "")
                              for n in root.iter("node")), timeout=75)
    capture("pbr-saved")
    raw = read_document(MATERIAL)
    check_maps(raw)
    assert original_recipe() == recipe
    with (OUT / MATERIAL).open("xb") as file:
        assert file.write(raw) == len(raw)
    digest = hashlib.sha256(raw).hexdigest()
    (OUT / "material-pbr.sha256").write_text(digest+"\n", encoding="ascii")
    print("PASS Android UI PBR generation, mapped preview, actual ZIP document creation and readback,"
          " unchanged prior JSON,", len(raw), "bytes SHA256", digest, flush=True)


if __name__ == "__main__":
    main()
