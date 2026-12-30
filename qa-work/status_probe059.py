"""Single-call transport observation for a failing candidate route.

No implementation of the watched service here. No retry. No response body,
headers, query, credentials, IP or exception text in the report. Never label
an unavailable integration as a passed end-to-end test.
"""
from pathlib import Path
import sys
import os
import json
import subprocess
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import public_web
import commons_images059 as original


def replay(raw, root):
    """Same bytes, unmodified parser and its own helpers, no second network call."""
    app = Path(root) / "bob-python"
    if not (app / "commons_images059.py").is_file():
        raise ValueError("Missing control implementation")
    code = """
import sys, json, socket
from unittest.mock import patch
sys.path.insert(0,sys.argv[1])
import commons_images059 as implementation
raw=sys.stdin.buffer.read(implementation.CAP+2)
with patch.object(socket,'create_connection',side_effect=AssertionError), patch.object(socket,'getaddrinfo',side_effect=AssertionError):
    try:
        result=implementation.parse(raw,'wood texture')
        print(json.dumps(['accepted',result],sort_keys=True,ensure_ascii=True))
    except Exception as exc:
        reasons={'limit':'limit','response':'envelope','no verified visual metadata':'no rows'}
        print(json.dumps(['rejected',type(exc).__name__,reasons.get(str(exc),'other')]))
"""
    proc = subprocess.run([sys.executable, "-I", "-B", "-c", code, str(app.resolve())],
                          input=raw, capture_output=True, timeout=30)
    if proc.returncode:
        raise RuntimeError("Unable to run isolated control parser")
    return json.loads(proc.stdout)


def compare(raw, candidate, joint):
    before = replay(raw, candidate)
    after = replay(raw, joint)
    same = before == after
    result = {"same_result": same, "candidate": before[0], "joint": after[0]}
    if same and before[0] == "accepted":
        result["matching_rows"] = len(before[1]["links"])
    elif same:
        result["reason"] = before[2]
    return result


def observe():
    status={"response":False, "parsed":False}
    read=public_web.PinnedHTTPS.getresponse
    parse=original.parse

    def intercepted(connection):
        response=read(connection)
        status.update(response=True,code=int(response.status),
                      json=response.getheader("Content-Type","").lower().startswith("application/json"),
                      identity=response.getheader("Content-Encoding","identity").lower()=="identity",
                      retry_after=bool(response.getheader("Retry-After")))
        return response

    def parsed(raw,query):
        status["comparison"] = compare(raw, "candidate-control", ".")
        status.update(at_parser=True,within_limit=len(raw)<=original.CAP)
        try:
            document=json.loads(raw)
            status["api_error"]=isinstance(document.get("error"),dict)
            status["warning"]="warnings" in document
            pages=document.get("query",{}).get("pages",[])
            status["pages"]=len(pages)
            status["have_metadata"]=sum("imageinfo" in item for item in pages)
            status["api_error_type"]=next((label for label in ("ratelimited","badvalue","maxlag","missingparam","permissiondenied","readapidenied","srsearch-text-disabled","search-error","badtoken","nosuchmodule","internal_api_error")
                                            if document.get("error",{}).get("code","")==label),None)
        except (ValueError,TypeError,AttributeError):
            status["invalid_envelope"]=True
        data=parse(raw,query)
        status.update(parsed=True,links=len(data["links"]))
        return data

    with patch.object(public_web.PinnedHTTPS,"getresponse",intercepted),patch.object(original,"parse",parsed):
        try:
            original.run("wood texture")
        except Exception as error:
            status.update(error_class=type(error).__name__)
    print("CANDIDATE TRANSPORT",status,flush=True)
    if not status["parsed"] or not status.get("comparison", {}).get("same_result"):
        raise SystemExit(1)


if __name__=="__main__":
    if os.getenv("GITHUB_ACTIONS")!="true":
        raise SystemExit("Only run in a disposable CI checkout.")
    observe()
