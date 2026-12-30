"""Opt-in CPU sketch sweep. Compare the raw RGB data with SketchSweep059 output."""
import argparse
import hashlib
from pathlib import Path
import statistics
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bob-python"))
from graphics_studio059 import CASES
from creative_recipe import SHAPES
from png_alpha056 import decode
from sketch_preview059 import DIRECTIONS
from sketch_renderer059 import render
from template_preset import parse


def primitives(shape, count):
    base = parse("Wymodeluj szafkę")
    base["materials"] = base["materials"][:1]
    base["parts"] = [dict(name="element" + str(i), shape=shape, material="primary", bevel=.014,
                          size=[.5, .4, .21 if shape == "torus" else .65],
                          position=[.006*i, .009*(i % 3), .004*i], rotation=[5, 20, 10+3*i])
                     for i in range(count)]
    return base


def cases(stress):
    for name, (phrase, _) in CASES.items():
        yield name, parse("Zrób model 3D " + phrase)
    for shape in SHAPES:
        yield shape, primitives(shape, 1)
    if stress:
        yield "dense", primitives("torus", 40)


def android_results(path):
    results = {}
    if path:
        for row in path.read_text(encoding="utf-8-sig").splitlines():
            if row.startswith("SKETCH059 "):
                _, name, view, digest, micros, heap = row.split()
                if (name, view) in results:
                    raise ValueError(f"Duplicated result for {name} {view}")
                results[name, view] = digest, int(micros), int(heap)
    return results


def memory_check():
    """Run separately because allocation tracking substantially changes render times."""
    import gc
    import tracemalloc

    for name, recipe in cases(False):
        if name not in ("bench", "planter"):
            continue
        gc.collect()
        tracemalloc.start()
        try:
            image = render(recipe, "studio")
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        if not image or peak >= 16*1024*1024:
            raise AssertionError((name, "Python allocation peak", peak))
        print(f"PASS {name} peak {peak} Python bytes during render", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--android-log", type=Path, help="Standard output of the Java test")
    parser.add_argument("--stress", action="store_true", help="Include 40 overlapping toroids")
    parser.add_argument("--previews", type=Path, help="Optional new folder for the synthetic PNG previews")
    parser.add_argument("--memory-only", action="store_true", help="Track allocations for two isolated sketches")
    args = parser.parse_args()
    if args.memory_only:
        memory_check()
        return
    expected = android_results(args.android_log)
    if args.previews:
        args.previews.mkdir()
    elapsed, seen = [], set()
    for name, recipe in cases(args.stress):
        for view in DIRECTIONS:
            start = time.perf_counter()
            image = render(recipe, view)
            micros = int((time.perf_counter()-start)*1_000_000)
            w, h, stride, raw, _, _ = decode(image)
            if (w, h, stride) != (320, 320, 3):
                raise AssertionError((name, view, w, h, stride))
            digest = hashlib.sha256(raw).hexdigest()
            print("SKETCH059", name, view, digest, micros, flush=True)
            if args.previews:
                with (args.previews / f"{name}-{view}.png").open("xb") as target:
                    target.write(image)
            if args.android_log and ((name, view) not in expected or expected[name, view][0] != digest):
                raise AssertionError(f"Missing or different Android RGB data for {name} {view}")
            elapsed.append(micros)
            seen.add((name, view))
    print(f"PASS {len(seen)} Python sketches, median {statistics.median(elapsed)/1000:.2f} ms")
    if args.android_log:
        if seen != set(expected):
            raise AssertionError("Unexpected rows in the Android log")
        times = [value[1] for value in expected.values()]
        peak = max(value[2] for value in expected.values())
        print(f"PASS {len(seen)} exact RGB comparisons, Java median {statistics.median(times)/1000:.2f} ms,"
              f" largest observed Java heap sample {peak} bytes after decode")


if __name__ == "__main__":
    main()
