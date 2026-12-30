"""Opt-in map timing and cross-platform pixel comparison. No images are saved."""
import argparse
import hashlib
from pathlib import Path
import sys
import time
import tracemalloc

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bob-python"))
from material_jobs import TYPES, generate_maps, png_bytes, preset
from pbr_verify054 import _scan


def android_results(path):
    results = {}
    if path:
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("MAP059 "):
                _, size, kind, name, digest = line.split()
                key = (int(size), kind, name)
                if key in results:
                    raise ValueError(f"Duplicated result for {key}")
                results[key] = digest
    return results


def check_map(size, channels, raw):
    tracemalloc.start()
    try:
        png = png_bytes(size, size, raw, channels)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    seams, pixels = _scan(png, size, channels)
    if not seams:
        raise AssertionError("Mismatched edges")
    stride = size*channels
    with memoryview(pixels) as result, memoryview(raw) as expected:
        for y in range(size):
            first = (stride+1)*y+1
            if result[first:first+stride] != expected[y*stride:(y+1)*stride]:
                raise AssertionError(f"Changed row {y}")
    return peak


def run(size, expected):
    total = peak = 0
    count = 0
    for i, kind in enumerate(TYPES):
        recipe = preset(kind, size, 2147483647-i)
        recipe.update(scale=[1, 8, 2.5][i % 3], color=[1, .1, .56789] if i % 2 else [0, .9, .1222])
        wall = time.perf_counter()
        start = time.process_time()
        maps = generate_maps(recipe)
        cpu = time.process_time()-start
        total += cpu
        print("GENERATE059", size, kind, "cpu_s", round(cpu, 4), "wall_s",
              round(time.perf_counter()-wall, 4), flush=True)
        for name, (raw, channels) in maps.items():
            peak = max(peak, check_map(size, channels, raw))
            digest = hashlib.sha256(raw).hexdigest()
            print("MAP059", size, kind, name, digest, flush=True)
            if expected is not None and expected.pop((size, kind, name), None) != digest:
                raise AssertionError(f"Missing or different Android pixels for {size} {kind} {name}")
            count += 1
        del maps, raw
    print(f"PASS {count} maps at {size}, generation {total:.4f} s CPU, peak PNG allocations {peak} bytes")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--android-log", type=Path, help="Standard output of MapSweep059")
    parser.add_argument("--max-size", type=int, default=256, choices=(256, 512, 1024))
    args = parser.parse_args()
    expected = android_results(args.android_log) if args.android_log else None
    count = sum(run(n, expected) for n in (256, 512, 1024) if n <= args.max_size)
    if expected:
        raise AssertionError("Unexpected rows in the Android log")
    if args.android_log:
        print(f"PASS {count} exact Android/Python map comparisons")


if __name__ == "__main__":
    main()
