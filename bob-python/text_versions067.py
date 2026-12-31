"""Enumerate and select actual authorial versions, without asking a model."""
import re
from natural_chat import fold
from text_workshop065 import source,retained,lookup,digest,version,repair_anchor,valid
MISSING="Nie mam potwierdzonego tekstu z wersjami w bieżącym kontekście. Wróć do ostatniego tekstu lub wklej go do redakcji."
SELECT="Wybierz numer z właśnie pokazanej listy wersji tekstu."
def request(text):
    if not isinstance(text,str) or len(text)>200:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    if t in ("pokaz wersje tekstu","pokaz wersje tego tekstu","pokaz historie wersji tekstu","jakie wersje tekstu mamy","jakie mam wersje tekstu"):return ("list",0)
    m=re.fullmatch(r"(?:wroc do|przywroc|wybierz|pokaz) (?:wersji|wersje|wersja) (?:tekstu )?(?:nr )?([1-9][0-9]?)",t)
    if m:return ("pick",int(m[1]))
    if re.match(r"^(?:wroc do|przywroc|wybierz|pokaz) (?:wersji|wersje|wersja) tekstu\b",t):return ("pick",-1)
    return None
def key(d):return digest(d[0]),version(d[1])
def ancestry(history,d):
    chain=[];seen=set()
    while d and len(chain)<20:
        k=key(d)
        if k[1] is None or k in seen:break
        seen.add(k);chain.append(d)
        p=d[1].get("previous_digest065")
        if not p:break
        d=lookup(history,p,d[1].get("previous_version065"))
    return chain
def available(history,current):
    chain=ancestry(history,current)
    if not chain:return []
    root=key(chain[-1])
    # Oldest verified ancestor is the shared boundary; unrelated imported
    # documents have fresh version IDs even when bytes are identical.
    if not root[1] or chain[-1][1].get("previous_digest065"):return list(reversed(chain))[-8:]
    selected=[];seen=set()
    for d in reversed(history):
        k=key(d)
        if k in seen or k[1] is None:continue
        parent=ancestry(history,d)
        if parent and key(parent[-1])==root:
            seen.add(k);selected.append(d)
    current_key=key(current)
    if len(selected)>8:
        selected=selected[-8:]
        if all(key(d)!=current_key for d in selected):selected=[current]+selected[-7:]
    return selected
def handle(chat,text,cmd,a):
    mode,i=cmd;history=list(retained(chat));current=source(chat,a);chat.add("user",text)
    if not current:return chat.result(MISSING)
    marker=repair_anchor(*current)
    if mode=="list":
        versions=available(history,current)
        if not versions:return chat.result(MISSING,anchor=marker)
        lines=["Zachowane wersje tego tekstu:"]
        entries=[]
        for n,d in enumerate(versions,1):
            sha,v=key(d);entries.append([sha,v])
            label=" (aktualna)" if key(d)==key(current) else ""
            preview=" ".join(d[0].split())[:60]
            lines.append(f"{n}. {preview} ({len(d[0])} znaków){label}")
        lines.append("Napisz „Wróć do wersji tekstu 1” lub podaj inny numer z listy.")
        return chat.result("\n".join(lines),anchor={**marker,"text_versions067":entries})
    rows=a.get("text_versions067") if isinstance(a,dict) else None
    if not isinstance(rows,list) or not 1<=i<=len(rows)<=8 or not isinstance(rows[i-1],list) or len(rows[i-1])!=2:return chat.result(SELECT,anchor=marker)
    wanted=rows[i-1]
    d=lookup(history,*wanted)
    if d is None or all(list(key(v))!=wanted for v in available(history,current)):return chat.result(SELECT,anchor=marker)
    return chat.result(d[0],anchor=d[1])
