"""Opt-in repeated edit/reload sweep. Feed SketchHistorySweep059 output to compare RGB and summaries."""
import argparse
import base64
import hashlib
from pathlib import Path
import statistics
import sys
import tempfile
import time
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bob-python"))
from agent import Memory, Workspace
from gui import State
from local_blender059 import current, revision
from png_alpha056 import decode
from sketch_edit059 import specification, summary
from sketch_history059 import NO_REDO, MISSING
from sketch_preview059 import latest

ITEMS = ("ławkę", "stołek", "stół", "skrzynię", "donicę", "słupek", "latarnię", "ogrodzenie", "szafkę")
UNDO, REDO = "Cofnij zmianę szkicu 3D", "Ponów zmianę szkicu 3D"
COMMANDS = (
    "", "Zmień szerokość szkicu 3D na 137 cm", "Zmień materiał szkicu 3D na metal",
    "Zmień kolor szkicu 3D na #7E4B26", "Porównaj szkic 3D z poprzednią wersją",
    "Pokaż szkic 3D z tyłu", UNDO, UNDO, UNDO, REDO, REDO, REDO, UNDO,
    "Zmień wysokość szkicu 3D na 915 mm", REDO, UNDO, REDO,
    "Zmień wysokość szkicu 3D na 83 cm", UNDO, REDO, UNDO, UNDO, UNDO, UNDO, UNDO,
    REDO, REDO, REDO, REDO, REDO,
)
# F reproduces C after taking a different branch. The image must match, the revision must not.
EXPECTED = "ABCDDDCBABCDCEECEFEFECBAABCEFF"


class NoModel:
    def complete(self, *args, **kwargs):
        raise AssertionError("Unexpected inference")


def open_state(root):
    state = State(Workspace(root / "project"), Memory(str(root / "history.sqlite")), NoModel())
    state.creative.root = root / "jobs"
    state.materials.root = root / "materials"
    return state


def read_log(path, count):
    android = {}
    if path:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("HISTORY059 "):
                _, i, j, expected, rgb, desc, micros, heap = line.split()
                key = (int(i), int(j))
                assert key not in android
                android[key] = (expected, rgb, desc, int(micros)/1000, int(heap))
        assert len(android) == count*len(COMMANDS), len(android)
    return android


def timings(name, values):
    print(name, "count", len(values), "median_ms", round(statistics.median(values), 2),
          "p95_ms", round(sorted(values)[int(.95*(len(values)-1))], 2),
          "maximum_ms", round(max(values), 2), flush=True)


def series(root, count, android):
    (root / "project").mkdir()
    state = open_state(root)
    images = reloads = messages = max_png = 0
    elapsed = []
    try:
        for item, name in enumerate(ITEMS[:count]):
            references, by_state = {}, {}
            original = f"Wymodeluj lokalnie {name} z drewna 130x55x83 cm"
            for step, expected in enumerate(EXPECTED):
                text = COMMANDS[step] or original
                begin = time.perf_counter()
                response = state.chat.send(text)
                answer = response["answer"]
                messages += 2
                if step % 5 == 4:
                    state.m.db.close()
                    state = open_state(root)
                    reloads += 1
                chat = state.chat
                rows = chat.history()
                duration = (time.perf_counter()-begin)*1000
                elapsed.append(duration)
                assert len(rows) == min(messages, 40)
                assert rows[-2]["content"] == text and rows[-1]["content"] == answer
                anchor = latest(chat.db)
                assert anchor, (item, step, answer)
                key = revision(anchor)
                if expected not in references:
                    assert key not in references.values(), (item, step, answer)
                    references[expected] = key
                assert references[expected] == key, (item, step, answer)
                result = current(chat, anchor)
                assert result and "recover" not in result
                spec = specification(result["recipe"])
                desc = summary(spec)
                assert spec["width"] == (1.3 if expected == "A" else 1.37), (item, step, desc)
                assert spec["height"] == (.915 if expected == "E" else .83), (item, step, desc)
                assert spec["surface"] == ("wood" if expected in "AB" else "metal"), (item, step, desc)
                assert ("#7E4B26" in desc) == (expected == "D")
                if step == 4:
                    assert "obecny to #7E4B26" in answer
                if step in (14, 29):
                    assert answer == NO_REDO, (item, step, answer)
                if step == 24:
                    assert answer == MISSING
                image = step not in (0, 4, 14, 24, 29)
                assert ("media_id" in rows[-1]) == image, (item, step, answer)
                rgb = "-"
                if image:
                    raw = base64.b64decode(chat.media(rows[-1]["media_id"])["data"], validate=True)
                    w, h, channels, pixels, _, _ = decode(raw)
                    assert (w, h, channels) == (320, 320, 3)
                    rgb = hashlib.sha256(pixels).hexdigest()
                    label = "R" if step == 5 else "C" if expected == "F" else expected
                    assert by_state.setdefault(label, rgb) == rgb
                    images += 1
                summary_hash = hashlib.sha256(desc.encode()).hexdigest()
                if android:
                    assert android[item, step][:3] == (expected, rgb, summary_hash), (item, step, desc)
                png, archives = chat.db.execute("SELECT COUNT(png),COUNT(archive) FROM chat_media").fetchone()
                assert png <= 12 and archives == 0
                max_png = max(max_png, png)
                print("HISTORY059", item, step, expected, rgb, summary_hash, round(duration*1000), png, flush=True)
            assert len(references) == len(set(by_state.values())) == 6
        assert len(list((root / "jobs").glob("*/recipe.json"))) == count*6
        assert not list((root / "jobs").glob("*/output"))
        assert not list((root / "project").iterdir())
    finally:
        state.m.db.close()
    timings("Python", elapsed)
    if android:
        timings("JVM", [row[3] for row in android.values()])
        print("Maximum sampled JVM heap bytes", max(row[4] for row in android.values()))
    print("PASS history", count, "templates", messages, "messages", images, "previews", reloads, "SQLite reloads",
          max_png, "max stored PNGs", len(android), "matched Android turns")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--templates", type=int, default=1, choices=range(1, len(ITEMS)+1))
    parser.add_argument("--android-log", type=Path)
    args = parser.parse_args()
    assert len(EXPECTED) == len(COMMANDS)
    android = read_log(args.android_log, args.templates)
    with tempfile.TemporaryDirectory(prefix="bob-history-sweep-") as directory, \
            patch("creative_recipe.subprocess.run", side_effect=AssertionError("Unexpected process")), \
            patch("socket.socket.connect", side_effect=AssertionError("Unexpected connection")):
        series(Path(directory), args.templates, android)


if __name__ == "__main__":
    main()
