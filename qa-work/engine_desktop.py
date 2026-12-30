"""Verify chat->engine->chat on a developer machine using an isolated empty profile."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from model_profiles import PROFILES
from managed_engine import ManagedEngine
from agent import Memory, Workspace
from gui import State
import context_window059
from unittest.mock import patch
from model_budget059 import IDLE, RELEASED


def fetch_weights(path):
    profile=PROFILES["bielik15"]
    digest=hashlib.sha256()
    if not path.exists():
        subprocess.run(["curl.exe" if os.name=="nt" else "curl","--fail","--silent",
                        "--show-error","--retry","2","--location","--max-time","360",profile.url,
                        "-o",str(path)],check=True)
    assert path.stat().st_size==profile.size
    with path.open("rb") as src:
        for chunk in iter(lambda:src.read(4_194_304),b""):
            digest.update(chunk)
    assert digest.hexdigest()==profile.sha


def peak_kib(pid):
    if os.name=="nt":
        raw=subprocess.check_output(["powershell","-NoProfile","-Command",
                                     f"(Get-Process -Id {int(pid)}).PeakWorkingSet64"],text=True)
        return int(raw.strip())//1024
    return int(next(v.split()[1] for v in Path(f"/proc/{int(pid)}/status").read_text().splitlines() if v.startswith("VmHWM:")))


def main():
    report=[]
    path=Path(PROFILES["bielik15"].filename).absolute()
    fetch_weights(path)
    if len(sys.argv)==2 and sys.argv[1]=="--fetch-only":
        return
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        os.environ.update(HOME=td,USERPROFILE=td)
        opts={}
        if sys.platform=="linux":
            # Developer smoke check only. Windows uses the application's system call.
            def free():
                row=next(row for row in Path("/proc/meminfo").read_text().splitlines() if row.startswith("MemAvailable:"))
                return int(row.split()[1])*1024
            opts["ram"]=free
        manager=ManagedEngine(Path(sys.argv[1]),path,threads=3,logdir=folder,**opts)
        state=State(Workspace(folder),Memory(str(folder/"trial.db")),manager,False)
        send=lambda text:state.chat.send(text)["answer"]
        try:
            assert send("Zwolnij model z RAM")==IDLE
            previous=None
            state.chat.add("user","x=3;y=8;z=1; "*265)
            state.chat.add("assistant","x=2;y=7;z=1; "*265)
            previous_text = None
            for turn in range(3):
                start=time.monotonic()
                if not turn:
                    manager.ensure()
                prompt=("Napisz jedno krótkie zdanie o lesie. Odpowiedz w pięciu słowach." if turn==1
                        else "Napisz opis lasu w pięciu słowach.")
                counts=[]
                measure=context_window059.tokens
                def observe(*args):
                    value=measure(*args)
                    counts.append(value)
                    return value
                with patch.object(context_window059,"tokens",side_effect=observe):
                    reply=send(prompt)
                elapsed=time.monotonic()-start
                assert manager.is_ready() and manager.client.is_ready() and len(reply.strip())>0
                if turn==0:
                    print("Actual token measurements",counts,flush=True)
                    assert counts and max(counts)>4096
                    print("PASS actual desktop template and token count with long previous exchange",counts,flush=True)
                proc=manager.proc
                assert previous is None or proc is not previous and previous.poll() is not None
                assert "LOCAL_AGENT_API_KEY" in os.environ
                if os.name=="nt":
                    assert "Silnik już pracuje" in send("Porównaj modele")
                server_peak=peak_kib(proc.pid)
                assert 0<server_peak*1024<=5000000000
                stop=time.monotonic()
                assert send("Zwolnij model z RAM")==RELEASED
                wait=time.monotonic()-stop
                assert proc.poll() is not None and not manager.is_ready() and manager.proc is None
                assert "LOCAL_AGENT_API_KEY" not in os.environ
                assert path.stat().st_size==PROFILES["bielik15"].size
                assert send("Zwolnij model z RAM")==IDLE
                assert send(f"Przelicz {180+turn*60} l/h na l/min")==f"{180+turn*60} l/h = {3+turn} l/min."
                assert manager.proc is None
                row=dict(cycle=turn+1,engine_peak_KiB=server_peak,answer_chars=len(reply),words=len(reply.split()),cold_and_reply_s=round(elapsed,3),stop_s=round(wait,3))
                from writing_evidence059 import writing_evidence
                row.update(writing_evidence(reply, previous=previous_text))
                previous_text = reply
                print("PASS chat and process lifecycle",row,flush=True)
                previous=proc
                report.append(row)
            from engine_interrupt059 import check_interrupt
            report.append({"interruption":check_interrupt(state,manager)})
            if os.environ.get("BOB_RESIDENT")=="1":
                import engine_resident059
                engine_resident059.windows(state,manager,peak_kib)
        finally:
            manager.stop()
            state.m.db.close()
        fetch_weights(path)
        root=Path("result")
        root.mkdir(exist_ok=True)
        (root/"engine-desktop.json").write_text(json.dumps(report),encoding="utf-8")


if __name__=="__main__":
    main()
