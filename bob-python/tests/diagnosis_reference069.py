"""Conservative source-only relevance evidence for diagnosis candidate ranking.

Identifier tokens avoid substring/comment/string noise. Explicit Python and
Godot local imports/references can promote a module actually called at a
symptom-related statement. Only existing inventoried files are targets.
"""
import re
from project_read import scrub
IDENT=r"[A-Za-z_][A-Za-z_0-9]{0,80}"
PY_FROM=re.compile(r"^from ([A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)*) import ("+IDENT+r")(?: as ("+IDENT+r"))?\s*(?:#.*)?$")
PY_IMPORT=re.compile(r"^import ([A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)*)(?: as ("+IDENT+r"))?\s*(?:#.*)?$")
GD_IMPORT=re.compile(r'^\s*(?:const|var) ('+IDENT+r')\s*(?::=|=)\s*(?:preload|load)\(\s*["\']res://([A-Za-z0-9_./-]{1,140}\.gd)["\']\s*\)\s*(?:#.*)?$')
CAMEL=re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
def tokens(s):
    out=set()
    for word in re.findall(r"[A-Za-z0-9_]{2,100}",s):
        out.add(word.lower())
        out.update(p.lower() for sub in word.split("_") for p in CAMEL.split(sub) if len(p)>=2)
    return out
def masked(source,extension):
    """Mask quoted material and comments, preserving line count. Partial lexical view."""
    lines=[];quote=None;block=False
    hash_comment=extension in (".py",".gd")
    for line in source.splitlines():
        chars=list(line);i=0
        while i<len(line):
            if block:
                if line.startswith("*/",i):
                    chars[i:i+2]="  ";i+=2;block=False
                else:chars[i]=" ";i+=1
                continue
            if quote:
                if line[i]=="\\":
                    chars[i]=" ";i+=1
                    if i<len(line):chars[i]=" ";i+=1
                elif line.startswith(quote,i):
                    count=len(quote);chars[i:i+count]=" "*count;i+=count;quote=None
                else:chars[i]=" ";i+=1
                continue
            if (hash_comment and line[i]=="#") or (not hash_comment and line.startswith("//",i)):
                chars[i:]=" "*(len(line)-i);break
            if not hash_comment and line.startswith("/*",i):
                chars[i:i+2]="  ";i+=2;block=True;continue
            if line[i] in ("'","\"","\x60"):
                q=line[i];quote=q*3 if extension==".py" and line.startswith(q*3,i) else q
                count=len(quote);chars[i:i+count]=" "*count;i+=count;continue
            i+=1
        lines.append("".join(chars))
        if quote and len(quote)==1 and quote!="\x60":quote=None
    return lines
def path_score(path,keys):return len(tokens(path)&set(keys))
def examine(path,source,keys):
    ext="."+path.rsplit(".",1)[-1].lower();keyset=set(keys)
    raw=source.splitlines();clean=masked(source,ext)
    seen=set();hits=[];writes=[];links=[]
    for i,(original,code) in enumerate(zip(raw,clean),1):
        m=PY_FROM.fullmatch(original) if ext==".py" else None
        imp=PY_IMPORT.fullmatch(original) if ext==".py" else None
        gd=GD_IMPORT.fullmatch(original) if ext==".gd" else None
        # Reject lines that were wholly comments or literals; don't infer imports from them.
        if m and code.strip().startswith("from "):
            links.append((m[1].replace(".","/")+".py",m[3] or m[2],m[2],i));continue
        if imp and code.strip().startswith("import "):
            links.append((imp[1].replace(".","/")+".py",imp[2] or imp[1].split(".")[0],None,i));continue
        if gd and re.match(r"\s*(?:const|var)\s+",code):
            links.append((gd[2],gd[1],None,i));continue
        relevant=tokens(code)&keyset
        if relevant:
            seen.update(relevant)
            if len(hits)<6:hits.append({"line":i,"text":scrub(original)[:180]})
        if code.strip():writes.append((i,code,relevant))
    # Path name contributes only once executable evidence exists; weak fallback otherwise.
    score=(4 if seen else 1)*path_score(path,keys)+5*len(seen)+min(6,len(hits))
    if not hits:
        hits=[{"line":i+1,"text":scrub(s)[:120]} for i,s in enumerate(raw[:3])]
    return score,hits,links[:20],writes
def dependencies(rows,keys):
    keyset=set(keys);by_path={r["path"]:r for r in rows}
    for r in rows:
        links=r.pop("_links",[])
        for target,alias,symbol,import_line in links:
            if sum(x[1]==alias for x in links)!=1:continue
            if target not in by_path or target==r["path"]:continue
            t=by_path[target]
            # Require direct alias call, or module/function member call, in an actual source statement.
            call=re.compile(r"(?<![A-Za-z0-9_.])"+re.escape(alias)+(r"\s*\(" if symbol else r"\s*\.\s*"+IDENT+r"\s*\("))
            shadow=re.compile(r"(?<![A-Za-z0-9_.])"+re.escape(alias)+r"\s*(?:=|:=|\+=|-=|\*=|/=)(?!=)|(?:def|func)\s+"+IDENT+r"\s*\([^)]*\b"+re.escape(alias)+r"\b")
            if any(line>import_line and shadow.search(code) for line,code,_ in r["_writes"]):continue
            for line,code,rel in r["_writes"]:
                if line<=import_line or not call.search(code):continue
                matched=set(rel)|(tokens(symbol or alias)&keyset)
                if not matched:continue
                evidence={"caller":r["path"],"line":line,"import_line":import_line,"reference":symbol or alias}
                if evidence not in t.setdefault("dependencies",[]) and len(t["dependencies"])<4:
                    t["dependencies"].append(evidence)
                    base=12+4*min(4,len(matched))
                    # Real test modules are evidence only, never edited.
                    t["_bonus"]=max(t.get("_bonus",0),base+(6 if r["test"] else 0))
                break
    for r in rows:
        r["score"]+=r.pop("_bonus",0);r.pop("_writes",None)

BAD="Nie potwierdziłem listy kandydatów na przyczynę. Wybierz folder źródeł i opisz objaw."
STALE="Projekt lub odczytane pliki zmieniły się podczas wyszukiwania. Powtórz diagnozę."
def request(text):
    if not isinstance(text,str) or len(text)>1200:return None
    m=re.fullmatch(r"(?iu)(?:gdzie szukać przyczyny|gdzie szukac przyczyny|pokaż podejrzane pliki|pokaz podejrzane pliki|znajdź pliki związane z objawem|znajdz pliki zwiazane z objawem):\s*(.{3,1000})",text.strip())
    return m[1] if m else None
def run(chat,symptom):
    import diagnosis,hashlib
    from project_audit052 import safe_label
    try:
        w=chat.s.w;project=chat.project_key();listing=w.list_inventory()
        facts=diagnosis.rank_sources(listing["files"],w.read,symptom)
        chosen=[r for r in facts["candidates"] if r["score"]>0][:5]
        if not chosen:return "Nie znalazłem jednoznacznego kandydata w odczytanym kodzie. Opisz konkretnie, co nie działa."
        used={r["path"] for r in chosen}
        for row in chosen:used.update(e["caller"] for e in row.get("dependencies",[]))
        if chat.project_key()!=project or listing!=w.list_inventory() or any(hashlib.sha256(w.read(p).encode()).hexdigest()!=facts["fingerprints"].get(p) for p in used):return STALE
        out=[f"Kandydaci na przyczynę (odczytane pliki {facts['scanned']}, bez uruchamiania):"]
        for i,row in enumerate(chosen,1):
            out.append(f"{i}. {safe_label(row['path'])}")
            for e in row.get("dependencies",[])[:2]:out.append(f"   Jawne wywołanie z {safe_label(e['caller'])}:{e['line']} (import/odwołanie w wierszu {e['import_line']}).")
        if listing["truncated"] or facts["limited"]:out.append("Zakres odczytu ograniczony.")
        out.append("To priorytet dalszej diagnozy według nazw i jawnych zależności, nie dowód przyczyny. Nie zmieniłem kodu.")
        return "\n".join(out)
    except (OSError,ValueError,TypeError,KeyError,UnicodeError):return BAD

from diagnosis import CODE_EXT,keywords,is_test
from pathlib import Path
import hashlib
def rank_sources(list_files,read,text,max_bytes=2*1024*1024):
    from diagnosis_reference069 import path_score,examine,dependencies
    keys=keywords(text);rows=[];scanned=0;skipped=0;size=0
    paths=[p for p in list_files if Path(p).suffix.lower() in CODE_EXT]
    paths=sorted(set(paths),key=lambda p:(-path_score(p,keys),is_test(p),p))
    for p in paths[:150]:
        try:
            source=read(p)
            n=len(source.encode("utf-8"))
            if size+n>max_bytes:skipped+=1;continue
            size+=n;scanned+=1
            if len(source)>12000:skipped+=1;continue
            value,hits,links,writes=examine(p,source,keys)
            rows.append({"path":p,"score":value,"test":is_test(p),"size":n,"hits":hits,"sha256":hashlib.sha256(source.encode()).hexdigest(),"_links":links,"_writes":writes})
        except (ValueError,OSError,UnicodeError):skipped+=1
    dependencies(rows,keys)
    rows.sort(key=lambda r:(r["test"],-r["score"],r["path"]))
    # At most eight editable candidates, two test snippets. Tests are never edits.
    return {"candidates":[r for r in rows if not r["test"]][:8],"tests":sorted([r for r in rows if r["test"]],key=lambda r:-r["score"])[:2],"scanned":scanned,"skipped":skipped,"size":size,"limited":len(paths)>150 or skipped>0,"terms":keys,"fingerprints":{r["path"]:r["sha256"] for r in rows}}
