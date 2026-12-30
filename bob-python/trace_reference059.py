"""Verify the last frame locally before an optional fixed-address documentation lookup."""
import re
from typing import NamedTuple

import docs_lookup059 as docs
import research_more054
from division_trace059 import PY, LOG
from example_memory059 import digest
from function_probe059 import safe, require
from natural_chat import fold
from project_audit052 import read_bytes
from trace_audit052 import locations

MISSING=("Nie potwierdziłem wyjątku w bieżącym kodzie. Potrzebuję jednego raportu Pythona "
         "z wierszem źródłowym i rozpoznanym typem wyjątku. Nie wysłałem zapytania.")
STALE="Raport, kod lub projekt uległ zmianie. Sprawdź log ponownie."
NO_PRIOR="Najpierw podaj log, np. „Wyjaśnij błąd z logu blad.txt”."
NEXT="Aby sprawdzić opis, napisz „Sprawdź ten wyjątek w dokumentacji”."
LOCAL="Wyjaśnij błąd z logu"
LOOKUP="Sprawdź w dokumentacji błąd z logu"
FOLLOW={"sprawdz ten wyjatek w dokumentacji","sprawdz ten blad w dokumentacji",
        "poszukaj tego bledu w dokumentacji","znajdz rozwiazanie tego bledu w dokumentacji"}
START=(r"(?:(?:prosze|bob,?) )?(?:(wyjasnij|wytlumacz|co oznacza) (?:blad|wyjatek)|"
       r"((?:znajdz|sprawdz|poszukaj|wyszukaj) (?:w dokumentacji(?: pythona)? )?"
       r"(?:rozwiazani[ae] )?(?:blad|bledu|wyjatek|wyjatku))) z (?:logu|raportu) (?:w pliku )?")
FRAME=re.compile(r'  File "([^"\r\n]{1,400}\.py)", line ([1-9][0-9]{0,6}), in (?:<module>|[A-Za-z_][A-Za-z_0-9]{0,63})')
END=re.compile(r"([A-Z][A-Za-z]{1,31}Error): [^\r\n]{1,1024}")
TRACE="verified_trace059"


def request(text):
    if not isinstance(text,str) or len(text)>8000:
        return None
    t=re.sub(r"[ \t]+"," ",text.strip()).rstrip(" .?!")
    normal=fold(t)
    if normal in FOLLOW:
        return ("follow",None)
    m=re.match(START,normal)
    if not m:
        return None
    # Match the suffix in the original text to preserve case in file names.
    tail=re.search(r"(?:^| )("+LOG+r")(?: w dokumentacji(?: [Pp]ythona)?)?$",t,re.I)
    if not tail or fold(t[:tail.start(1)]).strip()!=m[0].strip() or not safe(tail[1][:-4]+".py"):
        return ("invalid",None)
    if m[1]:
        return ("local",tail[1]) if t.endswith(tail[1]) else ("invalid",None)
    return ("docs",tail[1]) if "w dokumentacji" in normal else ("invalid",None)


class Verified(NamedTuple):
    item:docs.Request
    line:int
    stamp:str


def inspect(w,path):
    require(isinstance(path,str) and re.fullmatch(LOG,path,re.I|re.ASCII) and safe(path[:-4]+".py"))
    inv=w.list_inventory()
    require(not inv["truncated"] and path in inv["files"])
    log=read_bytes(w,path).decode("utf-8")
    require("\x00" not in log and not re.search(r"\r(?!\n)",log))
    lines=log.replace("\r\n","\n").strip("\n").split("\n")
    require(4<=len(lines)<=2000 and lines[0]==PY and lines.count(PY)==1)
    end=END.fullmatch(lines[-1])
    require(end and not any(re.match("^(?:[A-Za-z_]+Error|[A-Za-z_]*Exception):",s) for s in lines[:-1]))
    item=docs.request("Wyjaśnij "+end[1]+" w Pythonie")
    require(item and item.name==end[1])
    frames=[i for i,s in enumerate(lines) if s.lstrip(" \t").startswith("File ")]
    require(frames and len(frames)<=100)
    i=frames[-1]
    require(FRAME.fullmatch(lines[i]) and i+1<len(lines)-1 and lines[i+1].startswith("    "))
    require(all(re.fullmatch(r"[ \t~^]+",v) for v in lines[i+2:-1]))
    refs=locations(lines[i],inv["files"])
    require(len(refs)==1 and safe(refs[0][0]) and refs[0][0].endswith(".py"))
    source_path,line=refs[0]
    source=read_bytes(w,source_path).decode("utf-8")
    require("\x00" not in source and not re.search(r"\r(?!\n)",source))
    code=source.replace("\r\n","\n").split("\n")
    snippet=lines[i+1].strip(" \t")
    require(1<=line<=len(code) and 1<=len(snippet)<=600 and not snippet.startswith("#"))
    require(code[line-1].strip(" \t")==snippet)
    require(log==read_bytes(w,path).decode("utf-8") and source==read_bytes(w,source_path).decode("utf-8"))
    return Verified(item,line,digest(path+"\n"+digest(log)+"\n"+source_path+"\n"+digest(source)))


def run(chat,req,anchor,progress=None,preview=None):
    mode,path=req
    if mode=="invalid":
        return MISSING,None
    project=chat.project_key()
    if mode=="follow":
        if not isinstance(anchor,dict) or anchor.get("kind")!="project_read" or anchor.get("scope")!=TRACE:
            return NO_PRIOR,None
        if anchor.get("project")!=project:
            return STALE,None
        path=anchor.get("report")
    try:
        checked=inspect(chat.s.w,path)
    except (ValueError,TypeError,OSError,UnicodeError,KeyError):
        return (STALE if mode=="follow" else MISSING),None
    if chat.project_key()!=project or (mode=="follow" and checked.stamp!=anchor.get("stamp")):
        return STALE,None
    if mode=="local":
        return (docs.local(checked.item,checked.line)+"\n"+NEXT,
                {"kind":"project_read","scope":TRACE,"report":path,"stamp":checked.stamp,"project":project})
    # No report, snippets, paths, exception details or search terms ever enter the HTTP reader.
    answer,links,sources=docs.run(checked.item,progress=progress,preview=preview,verified_line=checked.line)
    try:
        if project!=chat.project_key() or checked!=inspect(chat.s.w,path):
            return STALE,None
    except (ValueError,TypeError,OSError,UnicodeError,KeyError):
        return STALE,None
    return answer,research_more054.anchor(checked.item.query,links,sources)
