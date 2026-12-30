"""Verify three-source research for every combination of ten offline HTTP fixtures.

Run with --java-classpath pointing at compiled app classes, org.json and jsoup
to check the same responses with the Android parser on a desktop JVM.
Use --android only with the disposable emulator and bob-tests.apk from CI.
"""
import argparse
import base64
from hashlib import sha256
from http.client import HTTPResponse
from io import BytesIO
import itertools
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch
from urllib.parse import urlsplit


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bob-python"))
import public_web
import research
import research_audit059 as audit
import research_bundle054 as bundle
import research_export054 as export
import research_more054 as more
import source_links053


QUERY = "program RAM"
TITLE = "Program wymaga 99 GB wolnej pamięci RAM według samego nagłówka."
URLS = [f"https://{host}.example.org/read" for host in ("one", "two", "three")]
SEARCH = {"query": QUERY, "provider": "fixture",
          "links": [{"url": url, "label": TITLE, "snippet": TITLE} for url in URLS]}
VALUES = (4, 8, 16)
LINES = [f"Program wymaga {value} GB wolnej pamięci RAM podczas pracy." for value in VALUES]
CASES = list(itertools.product(range(10), repeat=3))


def fixture(i, kind):
    """Kinds 0 through 2 have matching visible bodies. Kind 9 only has a matching title."""
    if kind == 8:
        return b""  # timeout before headers
    content = LINES[i] if kind != 9 else "Wykres opisuje różnice w kolorach kolejnych rozdziałów."
    html = (f"<title>{TITLE}</title><script>Program wymaga 77 GB pamięci RAM.</script>"
            f"<h1>{TITLE}</h1><p>{content}</p>")
    encoding = "windows-1250" if kind == 2 else "UTF-8"
    body = html.encode("cp1250" if kind == 7 else encoding)
    if kind in (1, 4, 5, 6):
        framing = "Transfer-Encoding: chunked"
        cut = body.rindex("ę".encode("utf-8")) + 1
        parts = (body[:cut], body[cut:])
        body = b"".join(f"{len(part):04X};part={n}\r\n".encode("ascii") + part + b"\r\n"
                        for n, part in enumerate(parts))
        if kind == 6:
            body = body[:-2] + b"xx"  # lost separator
        if kind != 4:  # no terminating chunk
            body += b"0\r\nX-Trace: done\r\n"
            if kind != 5:  # no final line
                body += b"\r\n"
    else:
        framing = "Content-Length: " + str(len(body) + (9 if kind == 3 else 0))
    headers = f"HTTP/1.1 200 OK\r\nContent-Type: text/html; charset={encoding}\r\n{framing}\r\n\r\n"
    return headers.encode("ascii") + body


FRAMES = [[fixture(i, j) for j in range(10)] for i in range(3)]


class MemorySocket(BytesIO):
    def makefile(self, _mode):
        return self


def python_case(case):
    reads, progress, previews = [], [], []

    class Transport:
        def __init__(self, host, ip, timeout):
            self.host = host
            self.frame = None

        def request(self, method, path, headers):
            index = len(reads)
            reads.append(f"https://{self.host}{path}")
            self.raw = FRAMES[index][case[index]]
            if not self.raw:
                raise TimeoutError("fixture timeout")

        def getresponse(self):
            self.frame = HTTPResponse(MemorySocket(self.raw))
            self.frame.begin()
            return self.frame

        def close(self):
            if self.frame:
                self.frame.close()

    def controls(saved):
        return [list(link) for link in source_links053.verified(saved)]

    def quotes(saved):
        return [audit.quoted(row) for row in saved["read_sources"]]

    with patch.object(public_web, "PinnedHTTPS", Transport), \
            patch.object(public_web, "pinned_ip", lambda _: "192.0.2.1"):
        text, links, sources = research.run(
            QUERY, QUERY, search=lambda _: SEARCH, progress=progress.append,
            preview=lambda row: previews.append([row["url"], row["text"]]))
        anchor = more.anchor(QUERY, links, sources)
        summary, combined = bundle.combine(anchor)
        pair = audit.request(f"Czy zrodla S{max(2, len(links))} i S1 sie zgadzaja?")
        result, _ = audit.result(combined, pair)
        return {"reads": reads, "previews": previews, "progress": progress,
                "text": text, "links": links, "controls": controls(anchor), "quotes": quotes(anchor),
                "audit": result, "summary": summary, "bundle_controls": controls(combined),
                "bundle_quotes": quotes(combined), "report": export.report(anchor) or ""}


def run_emulator(fixtures, output):
    """Pin one local emulator and exchange only the generated fixtures and results."""
    serial = subprocess.check_output(["adb", "get-serialno"], text=True, timeout=15).strip()
    if not re.fullmatch(r"emulator-[0-9]+", serial):
        raise RuntimeError("The Android matrix requires a local emulator")
    adb = ["adb", "-s", serial]
    qemu = subprocess.check_output(adb + ["shell", "getprop", "ro.kernel.qemu"], text=True, timeout=15)
    if qemu.strip() != "1":
        raise RuntimeError("Android emulator not confirmed")
    prefix = "/data/local/tmp/bob-matrix-" + secrets.token_hex(8)
    remote_in, remote_out = prefix + ".json", prefix + ".jsonl"
    try:
        subprocess.run(adb + ["push", str(fixtures), remote_in], check=True, timeout=60)
        subprocess.run(adb + ["shell", "CLASSPATH=/data/local/tmp/bob-tests.apk", "app_process",
                              "/system/bin", "pl.localagent.ai.ResearchMatrix059", remote_in, remote_out],
                       check=True, timeout=600)
        subprocess.run(adb + ["pull", remote_out, str(output)], check=True, timeout=60)
    finally:
        subprocess.run(adb + ["shell", "rm", "-f", remote_in, remote_out], check=True, timeout=30)


def java_records(work, classpath=None, android=False):
    frames = [[base64.b64encode(raw).decode("ascii") for raw in source] for source in FRAMES]
    fixtures, output = work / "fixtures.json", work / "results.jsonl"
    fixtures.write_text(json.dumps({"search": SEARCH, "frames": frames}), encoding="utf-8")
    if android:
        run_emulator(fixtures, output)
    else:
        source = HERE / "ResearchMatrix059.java"
        javac = ["javac"] if shutil.which("javac") else ["java", "-m", "jdk.compiler/com.sun.tools.javac.Main"]
        subprocess.run(javac + ["-encoding", "UTF-8", "-cp", classpath, "-d", str(work), str(source)], check=True)
        subprocess.run(["java", "-Xmx192m", "-XX:+UseSerialGC", "-XX:ActiveProcessorCount=1",
                        "-cp", str(work) + os.pathsep + classpath, "pl.localagent.ai.ResearchMatrix059",
                        str(fixtures), str(output)], check=True)
    with output.open(encoding="utf-8") as lines:
        for line in lines:
            yield json.loads(line)


def verify(case, record):
    def require(ok, what):
        if not ok:
            raise AssertionError(f"{case} {what}")

    good = [i for i, kind in enumerate(case) if kind < 3]
    count = len(good)
    links = [URLS[i] for i in good]
    controls = [[number, link] for number, link in enumerate(links, 1)]
    quotes = [[LINES[i]] for i in good]
    require(record["reads"] == URLS, "attempts")
    require(record["links"] == links, "retained links")
    for prefix in ("", "bundle_"):
        require(record[prefix+"controls"] == controls, prefix+"controls")
        require(record[prefix+"quotes"] == quotes, prefix+"quotes")
    text, summary, review, report = (record[key] for key in ("text", "summary", "audit", "report"))
    visible = "\n".join([text, summary, review, report, *record["progress"]])
    require(all(marker not in visible for marker in ("99 GB", "77 GB", "fixture timeout")), "non-body evidence")
    require([row[0] for row in record["previews"]] ==
            [url for url, kind in zip(URLS, case) if kind < 3 or kind == 9], "preview URLs")
    for url, body in record["previews"]:
        i = URLS.index(url)
        marker = f"Próba {i+1}/3 · "
        if i in good:
            marker += f"źródło [S{good.index(i)+1}]"
            require(body.endswith(LINES[i]) and "Pasują wszystkie hasła" in body, "preview evidence")
        else:
            marker += "pominięto. Brak pasującego tekstu."
        require(body.startswith(marker) and "99 GB" not in body and "77 GB" not in body, "preview numbering")
    missed = case.count(9)
    if count < 3:
        require(f"błąd odczytu {3-count-missed}, brak pasującej treści {missed}" in text, "coverage")
    for i, kind in enumerate(case):
        host = urlsplit(URLS[i]).hostname
        if i in good:
            number = good.index(i) + 1
            require(f"[S{number}] „{LINES[i]}”" in text and f"„{LINES[i]}”" in summary, "body evidence")
        else:
            require(URLS[i] not in visible and LINES[i] not in visible, "unconfirmed source")
            if kind != 9:
                reason = "Nie odczytałem " + host + " ("
                require(reason in text and any(line.startswith(reason) for line in record["progress"]), "reason")
    expected = [f"[S{n}] {url}" for n, url in controls]
    for section in (text, summary, report):
        require(re.findall(r"^\[S\d+\] https://[^\s]+", section, re.M) == expected, "source order")
    require(report.count("UTC") == count and "GB" not in report, "local manifest")
    if count == 0:
        require("Nie potwierdzam odpowiedzi." in text and not report and "[S1]" not in review, "no evidence")
    elif count == 1:
        require("bez niezależnego porównania" in text and "nie ma obu wskazanych źródeł" in review, "one source")
    else:
        require(f"[S{count}] {VALUES[good[-1]]} GB, [S1] {VALUES[good[0]]} GB" in review, "pair values")
        require(re.findall(r"^\[S\d+\] https://[^\s]+", review, re.M) == [expected[-1], expected[0]],
                "pair links")
    return count


def check(name, records):
    histogram = [0] * 4
    digest = sha256()
    for case, record in zip(CASES, records, strict=True):
        histogram[verify(case, record)] += 1
        fields = ["reads", "controls", "quotes", "previews", "bundle_controls", "bundle_quotes"]
        digest.update(json.dumps([record[key] for key in fields]).encode("ascii"))
    if histogram != [343, 441, 189, 27]:
        raise AssertionError(f"{name} retained {histogram}")
    print(f"PASS {name} offline {len(CASES)} triples, retained 0/1/2/3 {histogram}, {digest.hexdigest()}",
          flush=True)
    return digest.digest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--java-classpath")
    mode.add_argument("--android", action="store_true")
    args = parser.parse_args()
    reference = check("Python", map(python_case, CASES))
    if args.java_classpath or args.android:
        with tempfile.TemporaryDirectory() as temp:
            name = "Android emulator" if args.android else "JVM"
            records = java_records(Path(temp), args.java_classpath, args.android)
            if check(name, records) != reference:
                raise AssertionError("Different source links, quotes or preview evidence between platforms")
            print("PASS matching offline previews and confirmed sources")
