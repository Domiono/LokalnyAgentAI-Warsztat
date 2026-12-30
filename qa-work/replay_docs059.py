"""Replay a recorded public documentation set, separate from live app connectivity tests."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bob-python"))
import docs_lookup059
import docs_discovery
import format_support059
import public_web


SOURCES = HERE / "recorded_docs059.json"
INDEXES = HERE / "recorded_indexes059.json"
ALLOWED = {"docs.python.org", "docs.blender.org", "docs.godotengine.org"}
EXPECTED = {"blender-gltf.html": 2, "godot-export.html": 1}


def recorded(folder, download, allow_changed, indexes=False):
    docs = json.loads((INDEXES if indexes else SOURCES).read_text(encoding="utf-8"))
    if indexes:
        expected = {name + ".inv": root + "objects.inv" for name, root in
                    docs_discovery.selected_roots("Blender Godot Python")}
        if {name: info["url"] for name, info in docs.items()} != expected:
            raise ValueError("Unexpected index corpus")
    elif len(docs) != 13:
        raise ValueError("Unexpected corpus")
    for name, info in docs.items():
        host, _ = public_web.validate(info["url"])
        if host not in ALLOWED or (not indexes and not re.fullmatch(r"[a-z0-9-]+\.html", name)):
            raise ValueError("Unexpected corpus entry")
        path = folder / name
        if download:
            # No credentials or automatic redirects, and no files in the repo.
            subprocess.run(["curl", "--disable", "--fail", "--silent", "--show-error",
                            "--proto", "=https", "--max-time", "25", "--max-filesize", "2097152",
                            "--output", str(path), info["url"]], check=True)
        if path.is_symlink() or not 1 <= path.stat().st_size <= public_web.MAX_BYTES:
            raise ValueError("Missing or oversized document " + name)
        checksum = hashlib.sha256(path.read_bytes()).hexdigest()
        info["changed"] = info["sha256"] != checksum
        if info["changed"]:
            if not allow_changed:
                raise ValueError("Document changed since recording: " + name)
            print("CHANGED", name, checksum, flush=True)
    return docs


def replay(folder, docs, rounds):
    durations, outputs = [], {}
    for attempt in range(rounds):
        total = 0
        for name, info in docs.items():
            raw = (folder / name).read_bytes()
            start = time.thread_time_ns()
            page = public_web.extract(raw, info["url"])
            total += time.thread_time_ns() - start
            digest = hashlib.sha256(json.dumps(page, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
            if outputs.setdefault(name, digest) != digest:
                raise AssertionError("Inconsistent output for " + name)
            if attempt:
                continue
            if name.startswith("python-exception-"):
                hits = sum(bool(docs_lookup059._passage(page["evidence"], key))
                           for key in docs_lookup059._HINTS)
                if hits != 15:
                    raise AssertionError("Missing exception entry in " + name)
            elif len(format_support059.proof(info["url"], page["evidence"])) != EXPECTED.get(name, 0):
                raise AssertionError("Unexpected format evidence in " + name)
        durations.append(round(total / 1e6, 1))
    signature = hashlib.sha256(json.dumps(outputs, sort_keys=True).encode()).hexdigest()
    print("Python output digest", signature)
    print("Python thread CPU ms", durations, "median", statistics.median(durations))


def index_digest(rows):
    digest = hashlib.sha256()
    for row in rows:
        digest.update(("\t".join(row[k] for k in ("url", "name", "label", "kind")) + "\n").encode())
    return digest.hexdigest()


def replay_indexes(folder, docs, rounds, trace):
    """Report CPU separately from traced allocations, compare every field across platforms."""
    signatures = []
    for project, root in docs_discovery.selected_roots("Blender Godot Python"):
        name = project + ".inv"
        raw = (folder / name).read_bytes()
        info = docs[name]
        signature = None
        durations = []
        for _ in range(rounds):
            start = time.thread_time_ns()
            rows = docs_discovery.inventory(root, raw)
            durations.append(round((time.thread_time_ns() - start) / 1e6, 1))
            checksum = index_digest(rows)
            count = len(rows)
            del rows
            if count == 0 or (signature and checksum != signature):
                raise AssertionError("Inconsistent records in " + name)
            if not info.get("changed") and (info["records"] != count or info["records_sha256"] != checksum):
                raise AssertionError("Recorded output changed in " + name)
            signature = checksum
        signatures.append(signature)
        print("Python", name, "records", count, "digest", signature, "CPU ms median", statistics.median(durations))
        if trace:
            import gc
            import tracemalloc
            gc.collect()
            tracemalloc.start()
            try:
                rows = docs_discovery.inventory(root, raw)
                print("Python", name, "traced peak KiB", tracemalloc.get_traced_memory()[1] // 1024)
                del rows
            finally:
                tracemalloc.stop()
    return signatures


def java_replay(folder, rounds, classpath, out, signatures=None, inline=None):
    source = HERE / "ReplayDocs059.java"
    javac = ["javac"] if shutil.which("javac") else ["java", "-m", "jdk.compiler/com.sun.tools.javac.Main"]
    subprocess.run(javac + ["-encoding", "UTF-8", "-cp", classpath, "-d", str(out), str(source)], check=True)
    target = INDEXES if signatures else SOURCES
    checks = ["--indexes", *signatures] if signatures else list(docs_lookup059._HINTS)
    if inline:
        checks = ["--inline", str(inline)]
    heap = "-Xmx24m" if signatures else "-Xmx64m"
    subprocess.run(["java", "-Xms16m", heap, "-XX:+UseSerialGC", "-XX:ActiveProcessorCount=1",
                    "-cp", str(out) + os.pathsep + classpath, "pl.localagent.ai.ReplayDocs059",
                    str(folder), str(target), str(rounds), *checks], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--folder", type=Path, help="directory containing the requested recorded files")
    source.add_argument("--download", action="store_true", help="retrieve the listed files into a temporary directory")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--inline", action="store_true", help="compare embedded formatting using lxml (test only)")
    mode.add_argument("--indexes", action="store_true", help="compare 3 Sphinx indexes instead of 13 HTML pages")
    parser.add_argument("--trace-memory", action="store_true", help="measure traced Python allocations on indexes")
    parser.add_argument("--allow-changed", action="store_true", help="report changes and treat this as a new recording")
    parser.add_argument("--rounds", default=5, choices=(1, 3, 5, 7, 9), type=int)
    parser.add_argument("--java-classpath", help="compiled app classes, org.json and jsoup for desktop JVM")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        folder = args.folder or Path(work)
        if args.trace_memory and not args.indexes:
            parser.error("--trace-memory requires --indexes")
        docs = recorded(folder, args.download, args.allow_changed, args.indexes)
        signatures, inline = None, None
        if args.indexes:
            signatures = replay_indexes(folder, docs, args.rounds, args.trace_memory)
        elif args.inline:
            import inline_cases059
            inline = inline_cases059.compare(folder, docs, Path(work), args.rounds)
        else:
            replay(folder, docs, args.rounds)
        if args.java_classpath:
            java_replay(folder, args.rounds, args.java_classpath, Path(work), signatures, inline)


if __name__ == "__main__":
    main()
