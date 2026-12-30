"""Alternate real completed generations and local tools with the same model loaded.

Run only on synthetic data. Report counts and timings only, no text, PID or paths.
This separates the ability to keep a process alive from successful writing quality.
"""
import json
from pathlib import Path
import time
from writing_evidence059 import writing_evidence

# None requires a new completed generator task. Any other row must use no model.
CASES=[
    ("Napisz opis jeziora w pieciu slowach.",None),
    ("Przelicz 180 litrow na godzine. Podaj tylko liczbe.","Na jaką jednostkę przeliczyć 180 l/h?"),
    ("Nie rozumiem.","Podaj jednostkę docelową"),
    ("W kilogramach.","Nie można przeliczyć jednostek różnych wielkości."),
    ("Na litry na minute.","=3"),
    ("A 360?","=6"),
    ("Napisz opis rzeki w pieciu slowach.",None),
    ("Ile dni od 28 lutego 2028 do 1 marca 2028?","2 dni."),
    ("Skad ten wynik?","Uwzględniłem 29 lutego."),
    ("A dzien pozniej?","2028-03-02 (czwartek)"),
    ("Napisz opis lasu w pieciu slowach.",None),
    ("Zapamietaj, ze moj rower jest czerwony.","Zapamiętałem"),
    ("Jakiego koloru jest moj rower?","Twój rower jest czerwony."),
    ("Zamiast moj rower jest czerwony, zapamietaj, ze moj rower jest zielony.","Poprawiłem pamięć"),
    ("Jaki kolor ma moj rower?","Twój rower jest zielony."),
    ("Napisz opis chmury w pieciu slowach.",None),
    ("Zrob teksture PBR drewna kolor zielony szorstkosc 0.65 skala 4 ziarno 1024 256","Kolor #38764D"),
    ("Sprawdz ostatni material PBR","4/4 map poprawnych"),
    ("Napisz opis gory w pieciu slowach.",None),
    ("Zapomnij, ze moj rower jest zielony.","Usunąłem tę informację z pamięci."),
    ("Jaki kolor ma moj rower?","Nie widzę jednoznacznej odpowiedzi"),
    ("Napisz opis ogrodu w pieciu slowach.",None),
    ("Przelicz 960 l/h na l/min","=960 l/h = 16 l/min."),
]


def exercise(send,identity,completed,peak,where,out):
    original=identity()
    assert original
    stats=[]
    attempts=success=0
    before=completed()
    out.mkdir(exist_ok=True)
    for i,(prompt,expected) in enumerate(CASES):
        start=time.monotonic()
        answer=send(prompt)
        seconds=round(time.monotonic()-start,3)
        assert answer and identity()==original, (i,"session ended or process changed")
        after=completed()
        if expected is None:
            attempts+=1
            assert after>before,(i,"no new completed generation")
            ok=writing_evidence(answer)["word_limit_met"]
            success+=int(ok)
        else:
            assert after==before,(i,"deterministic command used the model")
            assert (answer==expected[1:] if expected.startswith("=") else expected in answer),(i,"unexpected tool reply")
            ok=True
        high=peak()
        assert 0<high*1024<=5000000000
        stats.append(dict(turn=i+1,mode="tool" if expected is not None else "model",
                          generation_delta=after-before,seconds=seconds,met=ok,engine_peak_kib=high))
        print("RESIDENT",where,stats[-1],flush=True)
        (out/("engine-resident-"+where+".json")).write_text(json.dumps(stats),encoding="utf-8")
        before=after
    assert len(stats)==23 and attempts==6
    print("PASS RESIDENT",where,"same engine across",len(stats),"messages and",len(stats)-attempts,
          "local tools; word-count results",success,"/",attempts,
          "engine peak KiB",max(r["engine_peak_kib"] for r in stats),flush=True)


def windows(state,manager,peak_kib):
    manager.stop()
    manager.ensure()
    log=Path(manager.logdir)/"local-agent-engine.log"
    def count():
        return log.read_bytes().count(b"prompt eval time")
    exercise(lambda q:state.chat.send(q)["answer"],lambda:manager.proc.pid if manager.is_ready() else None,
             count,lambda:peak_kib(manager.proc.pid),"desktop",Path("result"))
    assert "Zatrzymałem lokalny model." in state.chat.send("Zwolnij model z RAM")["answer"]
    assert manager.proc is None


def android(send_text,history,child,sandbox,out):
    def send(q):
        prior=history()
        send_text(q)
        start=time.monotonic()
        while time.monotonic()-start<440:
            time.sleep(1)
            rows=history()
            if len(rows)<2 or rows==prior or rows[-1]["role"]!="assistant":
                continue
            if rows[-2]["role"]=="user" and rows[-2]["content"]==q:
                return rows[-1]["content"].strip()
        raise RuntimeError("no response before deadline")
    def count():
        return sandbox("cat","cache/engine.log").count("prompt eval time")
    def peak():
        status=sandbox("cat","/proc/"+str(int(child()))+"/status")
        return int(next(row.split()[1] for row in status.splitlines() if row.startswith("VmHWM:")))
    exercise(send,child,count,peak,"android",out)
    assert "Zatrzymałem lokalny model." in send("Zwolnij model z RAM")
    assert child() is None
