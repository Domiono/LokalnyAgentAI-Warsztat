"""Optional render sweep against an installed, trusted Blender. No network calls."""
import argparse
import os
from pathlib import Path
import sys
import tempfile
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bob-python"))
from artifact_model import model_preview
from creative_recipe import CreativeJobs
from local_blender059 import archive
from png_alpha056 import decode
from template_preset import parse


CASES = {
    "bench": ("ławki 280x40x88 cm", [2.8, .4, .88]),
    "bollard": ("metalowego słupka 18x18x90 cm", [.18, .18, .9]),
    "cabinet": ("szafki 80x40x85 cm", [.8, .4, .85]),
    "crate": ("czarnej drewnianej skrzyni 90x70x65 cm", [.9, .7, .65]),
    "fence": ("ogrodzenia 12x0,14x1 m", [12, .14, 1]),
    "planter": ("kamiennej donicy 65x45x50 cm", [.65, .45, .5]),
    "stool": ("zielonego stołka z tkaniny 42x39x47 cm", [.42, .39, .47]),
    "streetlamp": ("czarnej metalowej latarni 1,2x0,4x3,8 m", [1.2, .4, 3.8]),
    "table": ("stołu 12x12x15 cm", [.12, .12, .15]),
}


def render(engine, kind, preview_dir):
    description, expected = CASES[kind]
    recipe = parse("Zrób model 3D " + description)
    if not recipe or recipe.get("name") != kind:
        raise AssertionError(f"{kind} failed preset lookup")
    started = perf_counter()
    with tempfile.TemporaryDirectory(prefix="bob-studio-qa-") as directory:
        jobs = CreativeJobs(Path(directory) / "jobs")
        job = jobs.prepare(recipe)
        report = jobs.render(job["job_id"], engine, expected_recipe=recipe)
        output = Path(job["directory"]) / "output"
        if report["dimensions_m"] != expected or report["objects"] != len(recipe["parts"]):
            raise AssertionError(f"{kind} inconsistent report")
        if report["glb_verified"]["external_references"] or len(report["texture_files"]) != 6:
            raise AssertionError(f"{kind} missing or external texture")
        for file in output.iterdir():
            if Path(directory).name.encode() in file.read_bytes():
                raise AssertionError(f"{kind} private directory name in {file.name}")
        preview, blob = archive(output, report)
        if model_preview(blob) != preview or preview != (output / "preview.png").read_bytes():
            raise AssertionError(f"{kind} preview mismatch")
        w, h, stride, pixels, _, _ = decode(preview)
        if (w, h) != (720, 540) or len(set(pixels[::stride])) < 16:
            raise AssertionError(f"{kind} empty or invalid preview")
        if preview_dir:
            with (preview_dir / (kind + ".png")).open("xb") as target:
                target.write(preview)
        print(f"PASS {kind} {len(recipe['parts'])} parts, ZIP {len(blob)} bytes, "
              f"{perf_counter() - started:.2f} s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--props", nargs="+", choices=list(CASES), default=list(CASES))
    parser.add_argument("--previews", type=Path, help="Optional new folder for the synthetic PNG previews only")
    args = parser.parse_args()
    engine = os.environ.get("BOB_QA_BLENDER")
    if not engine:
        parser.error("Set BOB_QA_BLENDER to a trusted Blender executable")
    if args.previews:
        args.previews.mkdir()
    for kind in dict.fromkeys(args.props):
        render(engine, kind, args.previews)


if __name__ == "__main__":
    main()
