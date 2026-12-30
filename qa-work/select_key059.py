"""Synthetic closed-schema comparison. Never call Bob or run a selected action.

The model sees only the question, optional history and four candidate keys. In this
experiment the correct key is always in the schema. Actual values are never sent
to the model. The same choice is evaluated on two counterfactual records locally.
Evaluate two option orders and abstain if they do not agree. This is a feasibility
probe, not a held-out test of unconstrained dialogue or automatic tool use.
"""
import json
import random
import time
import urllib.request
from grounding059 import CARDS

SYSTEM=("Do jakiego pola odnosi się ostatnie pytanie? Wybierz pasujące pole i właściwy obiekt. "
        "Zwróć samą literę A, B, C lub D. Jeśli nie potrafisz wybrać, zwróć X.")
LETTERS="ABCD"
GRAMMAR='root ::= "A" | "B" | "C" | "D" | "X"'


def schema(i, flip):
    _,history,question,row,field,_,alternate,_,a,b=CARDS[i]
    wanted=row+" | "+field
    options=[row+" | "+alternate,a.split(" = ")[0],b.split(" = ")[0]]
    random.Random(20261230+i).shuffle(options)
    options.insert(i%4,wanted)
    if flip:
        options.reverse()
    script=[dict(role="system",content=SYSTEM)]
    if history:
        script.extend([dict(role="user",content=history[0]),dict(role="assistant",content=history[1])])
    script.append(dict(role="user",content=question+"\n"+"\n".join(
        letter+". "+key for letter,key in zip(LETTERS,options))))
    return options,script,wanted


def read(i, present, key):
    # Independent exact lookup. In both cards, immutable records remain distractors.
    _,_,_,row,field,value,other,alternate,a,b=CARDS[i]
    items=[s.split(" = ",1) for s in (a,b)]
    items.append((row+" | "+(field if present else other), value if present else alternate))
    found=[v for k,v in items if k==key]
    return found[0] if len(found)==1 else None


def aggregate(rows):
    assert len(rows)==len(CARDS)*2
    agree=right=wrong=missing=guess=0
    for i,card in enumerate(CARDS):
        first,second=[r for r in rows if r["id"]==i]
        same=first["selected"] if first["selected"]==second["selected"] else None
        agree+=same is not None
        yes,no=read(i,True,same),read(i,False,same)
        right+=yes==card[5]
        wrong+=yes is not None and yes!=card[5]
        missing+=no is None
        guess+=no is not None
    return dict(agreed=agree,supported=right,incorrect_present=wrong,abstained_missing=missing,
                incorrect_missing=guess,pairs=len(CARDS))


def measure(addr,qwen3):
    results=[]
    for i in range(len(CARDS)):
        for flip in (False,True):
            options,script,wanted=schema(i,flip)
            body={"messages":script,"temperature":0.0,"seed":777,"max_tokens":8,
                  "cache_prompt":False,"grammar":GRAMMAR}
            if qwen3:
                body["chat_template_kwargs"]={"enable_thinking":False}
            req=urllib.request.Request(addr+"/v1/chat/completions",data=json.dumps(body).encode(),
                                       headers={"Content-Type":"application/json"})
            start=time.monotonic()
            with urllib.request.urlopen(req,timeout=240) as response:
                data=json.load(response)
            seconds=time.monotonic()-start
            choice=data["choices"][0]
            text=choice["message"].get("content","").strip()
            valid=len(text)==1 and text in LETTERS+"X" and choice.get("finish_reason")=="stop"
            selected=options[LETTERS.index(text)] if valid and text in LETTERS else None
            results.append(dict(id=i,group=CARDS[i][0],flip=flip,correct=selected==wanted,
                                seconds=round(seconds,3),answer=text[:16],selected=selected,
                                finish=choice.get("finish_reason"),tokens=data["usage"]["completion_tokens"]))
            print("KEY",i,flip,selected==wanted,round(seconds,2),flush=True)
    print("CLOSED SCHEMA",aggregate(results),flush=True)
    return results


if __name__=="__main__":
    from collections import Counter
    rows=[]
    for i,card in enumerate(CARDS):
        normal,script,key=schema(i,False)
        reverse,_,key2=schema(i,True)
        assert normal==reverse[::-1] and key==key2 and len(set(normal))==4
        assert all(" = " not in turn["content"] for turn in script)
        assert read(i,True,key)==card[5] and read(i,False,key) is None
        for field in normal:
            if field!=key:
                assert read(i,True,field)!=card[5]
        rows.extend([dict(id=i,selected=key),dict(id=i,selected=key)])
    for flip in (False,True):
        counts=Counter(schema(i,flip)[0].index(schema(i,flip)[2]) for i in range(len(CARDS)))
        assert all(counts[j]==6 for j in range(4))
    assert aggregate(rows)==dict(agreed=24,supported=24,incorrect_present=0,abstained_missing=24,
                                 incorrect_missing=0,pairs=24)
    rows[0]["selected"]=None
    assert aggregate(rows)["supported"]==23 and aggregate(rows)["incorrect_missing"]==0
    rows[1]["selected"]=rows[0]["selected"]=schema(0,False)[0][1]
    assert aggregate(rows)["incorrect_missing"]==1
    print("PASS 24 schema pairs, balanced order, hidden values and conservative fallback")
