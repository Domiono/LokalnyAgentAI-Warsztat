"""Repeatable, cross-client conversation workload. No network or model required."""
from pathlib import Path
import json
import math
import statistics
from scenarios import cases, fixtures

NAMES = ("Ola", "Adam", "Maja", "Tomek", "Zosia")
AFTER = (7, 18, 19, 3, 10)
GROUP = 20
COUNT = len(NAMES)*GROUP


def turns():
    for block, name in enumerate(NAMES):
        def row(prompt, answer):
            return dict(input=prompt, expect=answer)
        u=block+6
        version=417+block
        yield row("Bob, zapamietaj, ze mam na imie "+name+".", "Zapamiętałem: mam na imie "+name+".")
        yield row("Jak mam na imie?", "Masz na imię "+name+".")
        yield row(f"Przelicz {60*u} l/h na l/min",f"{60*u} l/h = {u} l/min.")
        yield row(f"A {60*(u+1)}?", f"{60*(u+1)} l/h = {u+1} l/min.")
        yield cases("funkcje")[0]
        yield cases("programowanie")[1]
        yield cases("kontekst")[0]
        yield cases("kontekst")[1]
        yield cases("kontekst")[3]
        yield cases("kontekst")[4]
        yield row(f"Zrob teksture PBR drewna kolor zielony szorstkosc 0.65 skala 4 ziarno {version} 256",
                  f"256×256. Kolor #38764D, szorstkość 65%, skala 4, ziarno {version}")
        yield row("Pokaz ostatni material PBR na kuli","Światło z lewej.")
        yield row("Zmien szorstkosc ostatniego materialu PBR na 0.38",
                  f"Kolor #38764D, szorstkość 38%, skala 4, ziarno {version}")
        yield row("Sprawdz ostatni material PBR","4/4 map poprawnych")
        yield cases("pamiec")[2]
        yield cases("rozmowa")[7]
        yield cases("rozmowa")[8]
        yield row("Bob, zacznijmy od nowa.", "Zaczynamy od nowa.")
        yield row("Jak mam na imie?", "Masz na imię "+name+".")
        yield row("Bob, zapomnij, ze mam na imie "+name+".", "Usunąłem tę informację z pamięci.")


def prepare(folder):
    for suite in ("funkcje","kontekst","programowanie"):
        fixtures(folder,suite)


def fingerprint(folder):
    return {f.name:f.read_bytes() for f in folder.iterdir() if f.is_file()}


def restart_after(i):
    return i%GROUP==AFTER[i//GROUP]


def check_history(log, items):
    assert len(items)==min(40,2*len(log)), (len(items),len(log))
    for request, actual_user, actual_reply in zip(log[-20:],items[::2],items[1::2]):
        assert actual_user["role"]=="user" and actual_user["content"]==request["input"]
        assert actual_reply["role"]=="assistant" and request["expect"] in actual_reply["content"]
    assert len(items)%2==0


def report(platform, times, samples):
    path=Path("result")/("mixed-"+platform+".json")
    path.parent.mkdir(exist_ok=True)
    data={"platform":platform,"turns":len(times),"samples":samples,
          "timing":"UI automation end-to-end including input and verification",
          "seconds": [round(x,3) for x in times]}
    if times:
        data.update(median=round(statistics.median(times),3),
                    p95=round(sorted(times)[math.ceil(.95*len(times))-1],3))
    path.write_text(json.dumps(data,indent=2),encoding="utf-8")
    print("MIXED",platform,"verified",len(times),"of",COUNT,
          "UI seconds median",data.get("median"),"p95",data.get("p95"),
          "last sample",samples[-1] if samples else None,flush=True)
