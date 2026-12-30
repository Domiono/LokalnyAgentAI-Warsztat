"""Compare PAIR059 records from the Android and desktop Actions job logs.

Use logs of one exact revision. Feed one or more plain .txt/.log files or a
directory. The report lists only suite names, case numbers and lengths. It does
not infer quality from equality. Missing records or mismatched inputs fail the
completeness check. Platform-specific output differences remain visible.
"""
import argparse
import json
from pathlib import Path
import re
from scenarios import cases
from turn_fingerprint059 import fingerprint

CLIENTS=("android","desktop")
HASH=re.compile(r"[a-f0-9]{64}")


def inputs(paths):
    for path in paths:
        if path.is_file():
            yield path
        elif path.is_dir():
            yield from (p for p in path.rglob("*") if p.is_file() and p.suffix.lower() in (".log",".txt"))
        else:
            raise ValueError("Missing test log")


def read(paths):
    rows={}
    for path in inputs(paths):
        with path.open(encoding="utf-8-sig",errors="replace") as stream:
            for line in stream:
                at=line.find('PAIR059 {"client":')
                if at<0:
                    continue
                try:
                    record=json.loads(line[at+8:])
                    platform=record["client"]
                    suite=record["suite"]
                    index=record["index"]
                    if platform not in CLIENTS or not re.fullmatch(r"[a-z0-9_]+",suite):
                        raise ValueError()
                    if type(index) is not int or index<0 or type(record["chars"]) is not int or record["chars"]<1:
                        raise ValueError()
                    if (not HASH.fullmatch(record["input"]) or not HASH.fullmatch(record["reply"]) or
                         (record["saved_input"] is not None and not HASH.fullmatch(record["saved_input"]))):
                        raise ValueError()
                except (KeyError,ValueError,TypeError):
                    raise ValueError("Unusable synthetic turn fingerprint") from None
                key=(suite,index,platform)
                if key in rows and rows[key]!=record:
                    raise ValueError("Multiple distinct observations for the same turn")
                rows[key]=record
    return rows


def expected():
    # zrodla and internet use independent page interception on the two systems.
    for path in sorted(Path(__file__).parent.glob("*.json")):
        if path.stem not in ("zrodla","internet") and not path.stem.startswith("recorded_"):
            yield path.stem


def compare(rows,suites):
    results={}
    for suite in suites:
        scenarios=cases(suite)
        result={"expected":len(scenarios),"paired":0,"identical":0,
                "missing":[],"different_request":[],"different_history":[],"different_reply":[]}
        for index,row in enumerate(scenarios):
            left,right=(rows.get((suite,index,target)) for target in CLIENTS)
            number=index+1
            if left is None or right is None:
                result["missing"].append(number)
                continue
            if not (left["input"]==right["input"]==fingerprint(row["input"])):
                result["different_request"].append(number)
                continue
            result["paired"]+=1
            if left["saved_input"]!=right["saved_input"]:
                result["different_history"].append(number)
            if left["reply"]==right["reply"]:
                result["identical"]+=1
            else:
                result["different_reply"].append((number,left["chars"],right["chars"]))
        results[suite]=result
    totals={k:sum(r[k] for r in results.values()) for k in ("paired","identical","expected")}
    return {"totals":totals,"suites":results}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs",nargs="+",type=Path)
    args=parser.parse_args()
    report=compare(read(args.logs),expected())
    print(json.dumps(report,indent=2))
    if report["totals"]["expected"]!=report["totals"]["paired"]:
        raise SystemExit(1)
