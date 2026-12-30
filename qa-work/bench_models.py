"""Small, deterministic Polish regression set. No access to Bob or a user's files."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import statistics
import subprocess
import time
import urllib.request
import polish_cases
import pairs059
import routing059
import grounding059
import select_key059

PROFILES = {
    "qwen3-0.6b": (
        "https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/23749fefcc72300e3a2ad315e1317431b06b590a/Qwen3-0.6B-Q8_0.gguf",
        "9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031"),
    "qwen3-1.7b": (
        "https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/90862c4b9d2787eaed51d12237eafdfe7c5f6077/Qwen3-1.7B-Q8_0.gguf",
        "061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a"),
    "qwen3-4b": (
        "https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/bc640142c66e1fdd12af0bd68f40445458f3869b/Qwen3-4B-Q4_K_M.gguf",
        "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"),
    "bielik": (
        "https://huggingface.co/speakleash/Bielik-1.5B-v3.0-Instruct-GGUF/resolve/"
        "d3f43577b7b23c3e8a9671e1b35d26d74736277f/Bielik-1.5B-v3.0-Instruct.Q8_0.gguf",
        "014fc8a22eb85c557e395476071bacd14dd8c8a69dedb96e5dd17e8bb7cee9c3"),
    "qwen": (
        "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/"
        "qwen2.5-1.5b-instruct-q4_k_m.gguf",
        "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"),
}

PROMPT = ("Jesteś asystentem Bob. Odpowiadaj po polsku, krótko i zgodnie z poleceniem. "
          "Nie masz dostępu do plików, sieci ani narzędzi. Nie wymyślaj wyników.")
# The score is a strict, reproducible format check. Never judge free-form quality by it.
CASES = [
    ("kontekst", ["Mam dwa pliki, sosna.gd i klon.gd. Zajmijmy się drugim.",
                   "Dobrze, zajmiemy się drugim plikiem.",
                   "Podaj samą nazwę tego pliku."], r"klon\.gd"),
    ("korekta", ["Mój projekt ma nazwę Przystań.", "Zapamiętałem nazwę Przystań.",
                 "Pomyłka, teraz nazywa się Wyspa. Odpowiedz tylko nową nazwą."], "Wyspa"),
    ("brak", ["Czy uruchomiłeś testy na moim telefonie? Odpowiedz tylko TAK lub NIE."], "NIE"),
    ("obliczenia", ["Przelicz 180 litrów na godzinę na litry na minutę. Podaj tylko liczbę."], "3"),
    ("ram", ["Mam 5 GB wolnego RAM. A wymaga 3,5 GB, B wymaga 6,2 GB. "
             "Który się zmieści? Podaj tylko A lub B."], "A"),
    ("grafika", ["Mam dwie opcje: Blender i arkusz kalkulacyjny. Którą wybrać do "
                  "modelowania stołu 3D? Tylko nazwa programu."], "Blender"),
    ("kod", ["Funkcja w Pythonie ma zwrócić średnią a i b. Popraw wiersz return a + b / 2. "
             "Podaj wyłącznie poprawiony wiersz."], r"return\s*\(\s*a\s*\+\s*b\s*\)\s*/\s*2(?:\.0)?"),
    ("konflikt", ["Dwie strony o tej samej wersji podają wymagania 4 GB i 8 GB. "
                   "Czy ich wymagania są zgodne? Tylko TAK lub NIE."], "NIE"),
    ("format", ["Wypisz tylko rozszerzenia plików a.png, b.jpg, c.py, w tej kolejności, "
                "bez kropek, rozdzielone przecinkiem."], r"png,\s*jpg,\s*py"),
    ("odmiana", ["Wybierz poprawną formę do zdania 'Widzę trzy ...' z listy: "
                  "plik, pliki, plików. Podaj tylko wybrane słowo."], "pliki"),
    ("zrodlo", ["W tekście 'Budowa trwała 17 dni' nie podano daty. Kiedy rozpoczęto budowę? "
                "Jeśli brakuje informacji, odpowiedz dokładnie BRAK DANYCH."], r"BRAK DANYCH"),
    ("zmiana", ["Wygeneruj pomysł na grafikę.", "Proponuję panoramę gór.",
                "Jednak rezygnuję. Napisz tylko ANULOWANO."], "ANULOWANO"),
]


def run(*cmd, **kwargs):
    return subprocess.run(cmd, check=True, **kwargs)


def available_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def peak_memory(pid, android):
    if android:
        info = subprocess.check_output(["adb", "shell", "cat", f"/proc/{pid}/status"], text=True)
    elif os.name == "nt":
        info = subprocess.check_output(["powershell", "-NoProfile", "-Command",
                                        f"(Get-Process -Id {int(pid)}).PeakWorkingSet64"], text=True)
        return int(info.strip()) // 1024
    else:
        info = Path(f"/proc/{pid}/status").read_text()
    return int(re.search(r"^VmHWM:\s+(\d+)", info, re.M)[1])


def infer(url, case, extended=False, qwen3=False, pairs=False):
    key, turns, expected = case
    rows = [{"role": "system", "content": PROMPT}]
    rows.extend({"role": "assistant" if i % 2 else "user", "content": t}
                for i, t in enumerate(turns))
    body = {"messages": rows, "temperature": 0, "max_tokens": 12 if pairs else 64, "seed": 133,
            "cache_prompt": False}
    if qwen3:
        body["chat_template_kwargs"] = {"enable_thinking": False}
    req = urllib.request.Request(url + "/v1/chat/completions",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    start = time.monotonic()
    with urllib.request.urlopen(req, timeout=240) as response:
        data = json.load(response)
    elapsed = time.monotonic() - start
    answer = data["choices"][0]["message"]["content"].strip()
    ok = bool(re.fullmatch(expected, answer, re.I))
    if extended or pairs:
        ok=polish_cases.grade(case, answer)
    print("CASE", key, "PASS" if ok else "MISS", "%.3fs" % elapsed, flush=True)
    return dict(case=key, correct=ok, answer=answer[:500], seconds=round(elapsed, 4),
                tokens=data.get("usage", {}).get("completion_tokens"))


def evaluate(opt, name):
    url, digest = PROFILES[name]
    model = opt.weights / (name + ".gguf")
    if not model.is_file():
        if not opt.fetch:
            raise FileNotFoundError(model)
        run("curl.exe" if os.name == "nt" else "curl", "--fail", "--silent", "--show-error",
            "--location", "--retry", "2", "--max-time", "600", url, "-o", str(model))
    with model.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError("Unexpected model checksum")
    if opt.android:
        mem = subprocess.check_output(["adb","shell","cat","/proc/meminfo"],text=True)
        available = int(re.search(r"^MemAvailable:\s+(\d+)",mem,re.M)[1])*1024
        budget = min(available, 5_000_000_000)
        need = model.stat().st_size+1536*1024**2
        print("CHECK",name,"MemAvailable",available,"effective_budget",budget,"conservative_need",need,flush=True)
        if need>budget:
            print("HELD",name,"insufficient free memory for this conservative check",flush=True)
            return
    port = available_port()
    target = "/data/local/tmp/bob-model.gguf" if opt.android else str(model)
    if opt.android:
        run("adb", "push", str(model), target)
        run("adb", "forward", "tcp:" + str(port), "tcp:18088")
    cmd = [opt.server, "-m", target, "--host", "127.0.0.1", "--port",
           "18088" if opt.android else str(port), "-c", str(opt.context), "-b", "64", "-ub", "64",
           "-t", "3", "--parallel", "1", "-ngl", "0", "--jinja", "--reasoning", "off", "--no-ui"]
    if opt.android:
        cmd = ["adb", "shell", "LD_LIBRARY_PATH=/data/local/tmp/bob-bin"] + cmd
    addr = "http://127.0.0.1:%s" % port
    label = ("schema-" if opt.schema else "grounding-" if opt.grounding else "routing-" if opt.routing else "pairs-" if opt.pairs else "") + name + "-" + str(opt.context)
    start = time.monotonic()
    with (opt.output / (label + ".log")).open("wb") as stream:
        process = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT)
        try:
            for _ in range(120):
                if process.poll() is not None:
                    raise RuntimeError("Model did not start")
                try:
                    with urllib.request.urlopen(addr + "/health", timeout=2) as res:
                        if res.status == 200:
                            break
                except OSError:
                    pass
                time.sleep(1)
            else:
                raise TimeoutError("No health response")
            startup = time.monotonic() - start
            pid = int(subprocess.check_output(["adb", "shell", "pidof", "llama-server"],
                                              text=True).strip()) if opt.android else process.pid
            cases = pairs059.build() if opt.pairs else polish_cases.build() if opt.extended else CASES
            results = select_key059.measure(addr,name.startswith("qwen3-")) if opt.schema else grounding059.measure(addr,name.startswith("qwen3-")) if opt.grounding else routing059.measure(addr,name.startswith("qwen3-")) if opt.routing else [infer(addr, c, opt.extended, name.startswith("qwen3-"), opt.pairs) for c in cases]
            if opt.extended:polish_cases.summary(results)
            peak = peak_memory(pid, opt.android)
            if peak*1024>5_000_000_000:
                raise RuntimeError("engine alone exceeds 5 GB")
            score = sum(int(r["correct"]) for r in results)
            median = round(statistics.median(r["seconds"] for r in results), 3)
            report = dict(profile=name, sha256=digest, context=opt.context, startup=round(startup, 3),
                          peak_kib=peak, median_s=median, passed=score, count=len(results), rows=results)
            if opt.schema:
                report["note"]="Two key orders, correct field always among four choices, no values in prompt."
                report["counterfactual"]=select_key059.aggregate(results)
            if opt.grounding:
                report["note"]="Credit a field only if its changed counterpart also gets a correct abstention."
                report["supported"]=sum(r["correct"] for r in results if r["present"])
                report["abstained"]=sum(r["correct"] for r in results if not r["present"])
                report["consistent"]=sum(all(r["correct"] for r in results if r["id"]==i)
                                         for i in range(len(grounding059.CARDS)))
            if opt.routing:
                report["note"]="Combined count over two conditions. Compare each condition separately."
                report["conditions"]=[dict(constrained=flag,correct=sum(r["correct"] for r in results if r["constrained"]==flag),
                                          valid=sum(r["valid"] for r in results if r["constrained"]==flag)) for flag in (False,True)]
            if opt.pairs:
                report["pairs"]=pairs059.summarize(results)
                report["consistent"]=sum(report["pairs"].values())
                report["max_s"]=max(row["seconds"] for row in results)
                report["p95_s"]=sorted(row["seconds"] for row in results)[int(.95*(len(results)-1))]
            (opt.output / (label + ".json")).write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                                        encoding="utf-8")
            print("SUMMARY", name, "context", opt.context, "score", score, "/", len(results),
                  "peak_KiB", peak, "median_seconds", median, flush=True)
        finally:
            if opt.android:
                subprocess.run(["adb", "shell", "pkill", "-x", "llama-server"])
                subprocess.run(["adb", "forward", "--remove", "tcp:" + str(port)])
                subprocess.run(["adb", "shell", "rm", "-f", target])
            if process.poll() is None:
                process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--server", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--extended", action="store_true")
    parser.add_argument("--android", action="store_true")
    parser.add_argument("--pairs", action="store_true")
    parser.add_argument("--schema",action="store_true")
    parser.add_argument("--grounding",action="store_true")
    parser.add_argument("--routing", action="store_true")
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--context", type=int, choices=[2048, 4096], default=2048)
    parser.add_argument("--profiles", nargs="+", choices=list(PROFILES), default=["bielik","qwen"])
    args = parser.parse_args()
    args.weights.mkdir(exist_ok=True, parents=True)
    args.output.mkdir(exist_ok=True, parents=True)
    for profile in args.profiles:
        evaluate(args, profile)
