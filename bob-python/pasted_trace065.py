"""Private in-chat full-stack Python traceback verification.

Report only exact local frame coordinates and built-in exception category. Do
not retain the pasted raw report, emit its arguments, execute or search online.
"""
import re
from natural_chat import fold
from trace_reference059 import FRAME,END
from division_trace059 import PY
from trace_audit052 import locations
from docs_lookup059 import request as docs_request, local
from function_probe059 import safe
from project_audit052 import read_bytes,safe_label
BAD="Nie potwierdziłem pojedynczego pełnego tracebacku Pythona. Wklej raport od Traceback do ostatniego typu wyjątku wraz z wierszami kodu."
STALE="Projekt lub odczytane pliki zmieniły się podczas kontroli. Wklej aktualny raport ponownie."
LABEL="Sprawdź wklejony traceback Pythona (surowa treść nie jest zapisywana)"
def request(text):
    if not isinstance(text,str) or len(text)>8000:return None
    t=text.replace("\r\n","\n")
    lines=t.split("\n")
    if lines[0]==PY:return t
    if len(lines)>1 and lines[1]==PY and " ".join(fold(lines[0]).split()).rstrip(" .!?:") in ("co jest nie tak","co sie stalo","co oznacza ten blad","sprawdz ten blad","zdiagnozuj ten blad","pomoz mi naprawic ten blad"):return "\n".join(lines[1:])
    # Catch malformed paste explicitly; keep raw report out of ordinary chat/inference.
    if any(x.strip()==PY for x in lines):return ""
    return None
def parse(text):
    if not text or "\x00" in text or "\r" in text:raise ValueError(BAD)
    lines=text.strip("\n").split("\n")
    if len(lines)<4 or len(lines)>200 or lines[0]!=PY or lines.count(PY)!=1:raise ValueError(BAD)
    end=END.fullmatch(lines[-1])
    if not end:raise ValueError(BAD)
    item=docs_request("Wyjaśnij "+end[1]+" w Pythonie")
    if not item or item.name!=end[1]:raise ValueError(BAD)
    frames=[];i=1
    while i<len(lines)-1:
        m=FRAME.fullmatch(lines[i])
        if m is None or i+1>=len(lines)-1 or not lines[i+1].startswith("    "):raise ValueError(BAD)
        ref=lines[i];fragment=lines[i+1].strip(" \t")
        if not fragment or len(fragment)>600 or fragment.startswith("#"):raise ValueError(BAD)
        frames.append((ref,fragment));i+=2
        while i<len(lines)-1 and re.fullmatch(r"[ \t~^]+",lines[i]):i+=1
        if len(frames)>25:raise ValueError(BAD)
    return item,frames
def inspect(text,files,read):
    item,frames=parse(text);snapshot={};out=[];verified=0;last=None
    for i,(ref,fragment) in enumerate(frames,1):
        hits=locations(ref,files)
        if len(hits)!=1 or not safe(hits[0][0]):continue
        path,line=hits[0]
        if path not in snapshot:
            try:snapshot[path]=read(path)
            except (OSError,ValueError):continue
        try:lines=snapshot[path].decode("utf-8").splitlines()
        except UnicodeError:continue
        label=f"Ramka {i}/{len(frames)}: {safe_label(path)}:{line}"
        if line<=len(lines) and lines[line-1].strip(" \t")==fragment:
            out.append(label+" — zgodna z bieżącym kodem.");verified+=1
            if i==len(frames):last=(path,line)
        else:out.append(label+" — fragment niezgodny z bieżącym kodem.")
    answer=[f"Traceback Python: {item.name}; ramki {len(frames)}, lokalnie potwierdzone {verified}/{len(frames)}."]
    answer+=out[:12]
    if len(out)>12:answer.append("Pokazuję pierwszych 12 dopasowanych ramek.")
    if last:
        answer.append(f"Ostatnia ramka zgodna: {safe_label(last[0])}:{last[1]}. To miejsce wystąpienia wyjątku, nie potwierdzona przyczyna.")
        answer.append(local(item,last[1]))
    else:answer.append("Ostatnia ramka nie jest potwierdzona; nie wskazuję przyczyny.")
    answer.append("Nie wyświetlam treści błędu ani bezwzględnych ścieżek. Nie uruchomiłem kodu, nie zmieniłem plików i nie wysłałem raportu.")
    return "\n".join(answer),snapshot
def run(chat,text):
    try:
        project=chat.project_key();w=chat.s.w;inv=w.list_inventory()
        if inv["truncated"]:return "Spis projektu niepełny; nie potwierdzam ramek raportu."
        answer,snapshot=inspect(text,inv["files"],lambda p:read_bytes(w,p))
        if chat.project_key()!=project or inv!=w.list_inventory() or any(read_bytes(w,p)!=b for p,b in snapshot.items()):return STALE
        return answer
    except (ValueError,OSError,UnicodeError,TypeError):return BAD
