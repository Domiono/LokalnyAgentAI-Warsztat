"""Opt-in desktop integration stress test. All data is temporary and synthetic.

Optional BOB_QA_BLENDER must point at an installed, trusted Blender executable.
This script interrupts only its own child process. No network or AI model needed.
"""
import argparse
import base64
import collections
import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time
import tracemalloc
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bob-python"))
from agent import Memory, Workspace
from artifact_model import model_preview
from gui import State
from local_blender059 import current, render
from pbr_verify054 import latest as check_material
from png_alpha056 import decode
from template_preset import parse

OBJECTS = ("ławkę", "szafkę", "donicę", "latarnię", "stołek", "stół", "skrzynię", "słupek", "ogrodzenie")
# In the optional mapped run use exactly the same order and sizes as MaterialProtocol.KINDS.
MAPPED_MATERIALS = ("asfaltu", "cegły", "betonu", "drewna", "kamienia", "metalu", "tkaniny", "piasku")
MATERIALS = ("metalu", "drewna", "asfaltu", "cegły", "tkaniny", "kamienia", "betonu", "piasku")


class Offline:
    def answer(self, *args, **kwargs):
        raise AssertionError("Unexpected AI request")


def stats(samples):
    ordered = sorted(samples)
    return {
        "count": len(ordered),
        "median_ms": round(statistics.median(ordered), 2),
        "p95_ms": round(ordered[math.ceil(.95*len(ordered))-1], 2),
        "max_ms": round(ordered[-1], 2),
    }


class Probe:
    def __init__(self, path):
        self.path = path
        self.project = path / "project"
        self.project.mkdir()
        self.times = collections.defaultdict(list)
        self.report = {}
        self.open()

    def open(self):
        self.state = State(Workspace(self.project), Memory(self.path/"history.sqlite"), Offline())
        self.state.creative.root = self.path / "models"
        self.state.materials.root = self.path / "materials"
        self.chat = self.state.chat
        self.db = self.chat.db

    def restart(self):
        self.db.close()
        self.open()

    def timed(self, name, action, *args):
        start = time.perf_counter()
        try:
            return action(*args)
        finally:
            self.times[name].append((time.perf_counter()-start)*1000)

    def drafts(self, count):
        ids = set()
        for i in range(count):
            w, d, h = 50+i, 32+(i*17)%65, 50+(i*23)%135
            text = f"Wymodeluj lokalnie {OBJECTS[i % len(OBJECTS)]} {w}x{d}x{h} cm"
            expected = parse(text)
            assert expected is not None, i
            response = self.timed("draft", self.chat.send, text)
            item = response["history"][-1].get("local_blender")
            assert item and item["recipe"] == expected, i
            assert item["job_id"] not in ids
            ids.add(item["job_id"])
            if (i+1) % 7 == 0 or i == count-1:
                self.timed("restart", self.restart)
                restored = self.chat.history()[-1].get("local_blender")
                assert restored == item
                assert len(self.chat.history()) == min(2*(i+1), 40)
        assert not list((self.path / "models").glob("*/output"))
        assert self.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0] == 0
        self.report["unique_drafts"] = len(ids)
        self.report["draft_history_rows"] = self.db.execute("SELECT COUNT(*) FROM chat_messages").fetchone()[0]

    def paired(self, engine, count, size):
        """Cross-check a locally generated map set, interrupted renders and a lost DB commit."""
        import io
        import zipfile
        from surface_transfer059 import FILENAME, inputs

        self.chat.send("Wymodeluj lokalnie drewnianą ławkę 130x55x83 cm")
        self.chat.send(f"Zrób teksturę PBR drewna {size} skala 4 ziarno 17")
        source = self.db.execute("SELECT archive FROM chat_media WHERE archive IS NOT NULL").fetchone()[0]
        self.chat.send("Przygotuj render szkicu 3D z PBR")
        self.restart()
        anchor = self.chat.last_anchor()
        task = current(self.chat, anchor)
        assert task["pbr"]["sha256"] == hashlib.sha256(source).hexdigest()
        assert task["pbr"]["resolution"] == size
        job = self.state.creative._job(task["job_id"])
        path = job / FILENAME
        assert path.read_bytes() == source
        expected = inputs(job, task["pbr"])
        path.write_bytes(source[:-1])
        request = {"job_id": task["job_id"], "engine": engine, "confirmation": True}
        with patch("creative_recipe.subprocess.run", side_effect=AssertionError("Unverified input")):
            try:
                render(self.state, request)
            except ValueError:
                pass
            else:
                raise AssertionError("A changed bundle was accepted")
        path.write_bytes(source)
        assert current(self.chat, anchor) == task and not (job / "output").exists()
        # A system Blender installation may switch working directories at startup.
        # Never allow a camera, map or output to depend on that directory.
        work = self.path / "próba 3D z odstępem"
        work.mkdir()
        run = subprocess.run

        def relocated(cmd, **kwargs):
            kwargs["cwd"] = work
            return run(cmd, **kwargs)

        with patch("creative_recipe.subprocess.run", side_effect=relocated):
            self.interruptions(engine, count, paired=True)
        assert not list(work.iterdir())
        assert path.read_bytes() == source
        blob = self.db.execute("SELECT archive FROM chat_media WHERE archive IS NOT NULL").fetchone()[0]
        with zipfile.ZipFile(io.BytesIO(blob)) as package:
            info = json.loads(package.read("report.json"))
            assert info["pbr"] == {"kind": "wood", "resolution": size}
            assert info["dimensions_m"] == [1.3, .55, .83]
            for key in ("basecolor", "normal", "orm"):
                assert package.read("primary_"+key+".png") == expected[key]
            for name in package.namelist():
                data = package.read(name)
                for marker in (work.name, task["job_id"], self.path.parent.name):
                    assert marker.encode("utf-8") not in data, name
        from graphics_portable059 import verify_render
        self.timed("isolated_reimport", verify_render, engine, blob)
        assert not list(self.project.iterdir())
        self.report["paired_material"] = {"size": size, "map_archive_bytes": len(source),
                                            "reimported": ["blend", "glb"]}

    def interruptions(self, engine, count, paired=False):
        task = current(self.chat, self.chat.last_anchor())
        req = {"job_id": task["job_id"], "engine": engine, "confirmation": True}
        job = self.state.creative._job(task["job_id"])
        milestones = ("primary_basecolor.png", "model.glb", "model.blend")
        observed = []

        def interrupt(cmd, **kwargs):
            limit = time.monotonic() + min(180, kwargs.pop("timeout"))
            marker = Path(cmd[-3] if paired else cmd[-1]) / milestones[len(observed) % len(milestones)]
            reached = False
            with subprocess.Popen(cmd, **kwargs) as child:
                try:
                    while child.poll() is None and time.monotonic() < limit:
                        if marker.is_file() and marker.stat().st_size:
                            reached = True
                            break
                        time.sleep(.025)
                finally:
                    if child.poll() is None:
                        child.terminate()
                        try:
                            child.wait(timeout=10)
                        except subprocess.TimeoutExpired:
                            child.kill()
                            child.wait(timeout=10)
            assert reached and child.returncode != 0, "Blender did not reach an interruptible phase"
            observed.append(marker.name)
            return subprocess.CompletedProcess(cmd, child.returncode)

        for _ in range(count):
            with patch("creative_recipe.subprocess.run", side_effect=interrupt):
                try:
                    self.timed("blender_interrupted", render, self.state, req)
                except ValueError as exc:
                    assert "przerwał" in str(exc)
                else:
                    raise AssertionError("An interrupted render was accepted")
            assert not (job / "output").exists() and not list(job.glob("render-*"))
            self.restart()
            assert current(self.chat, self.chat.last_anchor()) == task
            assert self.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0] == (2 if paired else 0)

        self.report["interrupted_at"] = observed
        with patch.object(self.chat, "add", side_effect=OSError("test database interruption")):
            try:
                self.timed("blender_completed", render, self.state, req)
            except OSError as exc:
                assert "database interruption" in str(exc)
            else:
                raise AssertionError("The simulated interruption was missed")
        self.restart()
        assert current(self.chat, self.chat.last_anchor()).get("recover") is True
        stamp = (job/"output"/"report.json").stat().st_mtime_ns
        recovery = {"job_id": task["job_id"], "recover": True, "confirmation": True}
        result = self.timed("recover", render, self.state, recovery)
        assert "Odzyskałem" in result["answer"]
        for i in range(24):
            if i % 6 == 0:
                self.restart()
            result = self.timed("reopen", self.chat.send, "Pokaż ostatni model 3D")
            assert "Nie zlecam ponownie" in result["answer"]
        assert (job/"output"/"report.json").stat().st_mtime_ns == stamp
        assert len(list((self.path/"models").glob("*/output"))) == 1
        self.restart()
        mid = self.chat.history()[-1]["media_id"]
        media = self.chat.media(mid)
        blob = base64.b64decode(media["archive"])
        assert model_preview(blob) == base64.b64decode(media["data"])
        count = self.db.execute("SELECT COUNT(*) FROM chat_media WHERE archive IS NOT NULL").fetchone()[0]
        assert count == 1
        self.report.update(model_archives_after_24_reopens=count, archive_bytes=len(blob))

    def materials(self, max_size, mapped=False):
        digests = {}
        for i, material in enumerate(MAPPED_MATERIALS if mapped else MATERIALS):
            if mapped:
                self.chat.send("Wymodeluj lokalnie " + OBJECTS[i])
                anchor = self.chat.last_anchor()
                before = current(self.chat, anchor)
                assert before is not None
            n = max_size if i == 0 else min(512, max_size) if i == 1 else 256
            result = self.timed("material_"+str(n), self.chat.send, f"Zrób teksturę PBR {material} {n}")
            assert f"{n}×{n}" in result["answer"], (i, n)
            kind = self.chat.last_anchor()["material"]
            self.restart()
            assert "4/4 z identycznymi" in check_material(self.db)
            if mapped:
                result = self.timed("mapped_sketch", self.chat.send, "Pokaż ostatni materiał PBR na szkicu 3D")
                assert f"(4 mapy {n} × {n})" in result["answer"]
                assert current(self.chat, anchor) == before
                row = self.db.execute("""SELECT png FROM chat_media WHERE message_id=(
                    SELECT COALESCE(r.source_id,m.id) FROM chat_messages m
                    LEFT JOIN chat_media_refs r ON r.message_id=m.id ORDER BY m.id DESC LIMIT 1)""").fetchone()
                width, height, stride, raw, _, _ = decode(row[0])
                assert (width, height, stride) == (320, 320, 3)
                digests[kind] = hashlib.sha256(raw).hexdigest()
                del raw, row
            for side in ("lewej", "prawej"):
                result = self.timed("sphere", self.chat.send,
                                    f"Pokaż ostatni materiał PBR na kuli ze światłem z {side}")
                assert "Światło z "+side in result["answer"]
        if mapped:
            assert len(digests) == len(MAPPED_MATERIALS)
            self.report["mapped_sketch_rgb"] = digests
        before = len(list((self.path/"materials").glob("*/output")))
        assert before == len(MATERIALS)
        self.restart()
        tracemalloc.start(1)
        try:
            for _ in range(25):
                history = self.timed("read_history", self.chat.history)
                assert len(history) == 40
            _, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        assert "4/4 z identycznymi" in check_material(self.db)
        self.report.update(completed_materials=before, python_history_peak_traced_bytes=peak)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--drafts", type=int, default=96, choices=range(20, 501), metavar="20..500")
    parser.add_argument("--interruptions", type=int, default=3, choices=range(0, 11))
    parser.add_argument("--max-size", type=int, default=512, choices=(256, 512, 1024))
    parser.add_argument("--paired", action="store_true", help="Use a real PBR archive in the Blender resilience run")
    parser.add_argument("--mapped", action="store_true", help="Render eight verified PBR sets on local sketches")
    parser.add_argument("--android-log", type=Path, help="Compare mapped_sketch_rgb from GraphicsStress059")
    args = parser.parse_args()
    if args.android_log and not args.mapped:
        parser.error("--android-log requires --mapped")
    engine = os.environ.get("BOB_QA_BLENDER")
    if args.paired and not engine:
        parser.error("--paired requires BOB_QA_BLENDER pointing at a trusted Blender executable")
    if engine:
        assert Path(engine).is_file()
    with tempfile.TemporaryDirectory(prefix="bob-graphics-qa-") as directory:
        probe = Probe(Path(directory))
        try:
            probe.drafts(args.drafts)
            print("PASS drafts", args.drafts, flush=True)
            if engine:
                if args.paired:
                    root = Path(directory) / "paired"
                    root.mkdir()
                    pair = Probe(root)
                    try:
                        pair.paired(engine, args.interruptions, min(512, args.max_size))
                        probe.report.update(pair.report)
                        probe.times.update(pair.times)
                    finally:
                        pair.db.close()
                else:
                    probe.interruptions(engine, args.interruptions)
                print("PASS real Blender interruptions, retry, recovery, storage", flush=True)
            else:
                print("SKIP Blender: BOB_QA_BLENDER unset", flush=True)
            probe.materials(args.max_size, args.mapped)
            if args.android_log:
                reports = [json.loads(row) for row in args.android_log.read_text(encoding="utf-8-sig").splitlines()
                           if row.startswith("{") and '"mapped_sketch_rgb"' in row]
                assert len(reports) == 1
                assert reports[0]["mapped_sketch_rgb"] == probe.report["mapped_sketch_rgb"]
                print("PASS eight exact RGB comparisons of verified material previews", flush=True)
            assert not list(probe.project.iterdir())
            probe.report["timings"] = {name: stats(rows) for name, rows in probe.times.items()}
            print(json.dumps(probe.report, sort_keys=True))
        finally:
            probe.db.close()


if __name__ == "__main__":
    main()
