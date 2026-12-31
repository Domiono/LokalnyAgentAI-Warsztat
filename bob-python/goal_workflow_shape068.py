"""Portable *type-role shape* of explicitly accepted verified local GoalFlow.
No paths, prompts, result values, tool authority or model weights persisted.
"""
from pathlib import PurePosixPath
import json,re,time
from natural_chat import fold
from goal_contract068 import digest
KEY="goal_workflow_shape068"
LIMIT=16
TTL=30*24*60*60*1000
MODES={"health","dimensions","metadata","structure","audio"}
TYPES={".csv",".json",".png",".wav",".zip",".glb"}
ADAPTERS={".csv":{"csvstructure"},".json":{"json"},".png":{"png"},".wav":{"wav"},".zip":{"zip"},".glb":{"glb","glbmeta"}}
def roles(spec,paths):
    try:return [[paths.index(path),kind] for kind,path in spec]
    except (ValueError,TypeError):return None
def valid_roles(rows,signature):
    if not isinstance(rows,list) or not 2<=len(rows)<=6:return False
    seen=set();indices=[]
    for row in rows:
        if not isinstance(row,list) or len(row)!=2 or type(row[0])!=int or not 0<=row[0]<len(signature) or row[1] not in ADAPTERS[signature[row[0]]] or tuple(row) in seen:return False
        seen.add(tuple(row));indices.append(row[0])
    return indices==sorted(indices) and set(indices)==set(range(len(signature)))
LEARN={"zapamietaj ten sposob","zapamietaj sposob tej kontroli","zapamietaj ten sposob sprawdzania"}
FORGET={"zapomnij sposob sprawdzania","zapomnij ten sposob sprawdzania"}
ACCEPT={"tak","tak sprawdz","tak, sprawdz","wykonaj te kontrole","tak, wykonaj te kontrole","tak, zrob tak samo"}
DECLINE={"nie","anuluj","nie, anuluj"}
def norm(t):return " ".join(fold(t).split()).rstrip(" .!?") if isinstance(t,str) else ""
def tail(t):
    if not isinstance(t,str) or len(t)>1600:return None
    pattern=r"(?iu)^(?:sprawd[źz](?: mi)? tak samo(?: pliki)?|sprawd[źz](?: mi)? w ten sam spos[oó]b(?: pliki)?|zr[oó]b t[ęe] sam[ąa] kontrol[ęe](?: dla)?|powt[oó]rz t[ęe] sam[ąa] kontrol[ęe](?: dla)?)\s+(.+)$"
    m=re.fullmatch(pattern,t.strip().rstrip(".!?"))
    return m[1] if m else None
def types(paths):return [PurePosixPath(p).suffix.lower() for p in paths]
def now():return int(time.time()*1000)
def records(raw,clock):
    try:
        if not isinstance(raw,str) or len(raw)>10000:return []
        obj=json.loads(raw)
        if not isinstance(obj,dict) or set(obj)!={"version","rows"} or obj["version"]!=1 or not isinstance(obj["rows"],list) or len(obj["rows"])>LIMIT:return []
        rows=[];seen=set()
        for r in obj["rows"]:
            if not isinstance(r,dict) or set(r)!={"project","types","mode","verified_ms","steps"}:continue
            if not isinstance(r["project"],str) or not re.fullmatch(r"[a-f0-9]{64}",r["project"]) or not isinstance(r["types"],list) or not 2<=len(r["types"])<=6 or any(t not in TYPES for t in r["types"]) or r["mode"] not in MODES or not valid_roles(r["steps"],r["types"]) or type(r["verified_ms"])!=int or r["verified_ms"]<0 or not 0<=clock-r["verified_ms"]<=TTL:continue
            k=r["project"],tuple(r["types"])
            if k in seen:return []
            seen.add(k);rows.append(r)
        return rows
    except (ValueError,TypeError,KeyError,RecursionError):return []
def encode(rows):return json.dumps({"version":1,"rows":rows},sort_keys=True,separators=(",",":"))
def select(raw,project,paths,clock):
    signature=types(paths)
    return next((r for r in records(raw,clock) if r["project"]==project and r["types"]==signature),None)
def remember(raw,project,paths,mode,spec,clock):
    signature=types(paths);steps=roles(spec,paths)
    if not isinstance(project,str) or not re.fullmatch(r"[a-f0-9]{64}",project) or not 2<=len(signature)<=6 or any(t not in TYPES for t in signature) or mode not in MODES or not valid_roles(steps,signature):return None
    rows=[r for r in records(raw,clock) if not(r["project"]==project and r["types"]==signature)]
    return encode([{"project":project,"types":signature,"mode":mode,"verified_ms":clock,"steps":steps}]+rows[:LIMIT-1])
def forget(raw,project,clock):return encode([r for r in records(raw,clock) if r["project"]!=project])
def load(chat):
    row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(KEY,)).fetchone()
    return row[0] if row else ""
def save(chat,raw):
    with chat.db:chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(KEY,raw))
def row_for(chat,paths):return select(load(chat),chat.project_key(),paths,now())
def fingerprint(row):return digest(row)
