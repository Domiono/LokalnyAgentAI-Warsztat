"""Catch unusable emulator tests before downloading toolchains or starting Android."""
from pathlib import Path
import re
from scenarios import cases, FILE_PAIRS


def valid(row):
    if not isinstance(row,dict):
        return False
    value,expect=row.get("input"),row.get("expect")
    if type(value) is not str or not value.isascii() or not value.strip() or len(value)>170:
        return False
    if type(expect) is not str or not expect.strip():
        return False
    if any(type(row.get(k,False)) is not bool for k in ("exact","restart","initial_caption")):
        return False
    if row.get("exact"):
        if value==expect:
            return False
    elif expect in value or re.fullmatch(r"[+-]?[0-9]+(?:[.,][0-9]+)?",expect.strip()):
        return False
    if "apply" in row:
        if row["apply"] not in ("save","undo") or row.get("file","Game.json") not in FILE_PAIRS:
            return False
    return True


def main():
    assert not valid({"input":"A 360?","expect":"6"})
    assert not valid({"input":"A 420?","expect":"7"})
    assert valid({"input":"A 360?","expect":"6","exact":True})
    assert not valid({"input":"3","expect":"3","exact":True})
    assert not valid({"input":"A 360?","expect":"6","exact":"true"})
    tests=turns=0
    for p in sorted(Path(__file__).parent.glob("*.json")):
        if p.name.startswith("recorded_"):
            continue
        tests+=1
        for i,row in enumerate(cases(p.stem)):
            if not valid(row):
                raise ValueError(f"{p.name} case {i} is not a distinct, testable Android turn")
            turns+=1
    print("PASS transcript preflight",tests,"suites",turns,"testable turns")


if __name__=="__main__":
    main()
