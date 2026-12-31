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
MODES={"health","dimensions","metadata","structure","audio","paired"}
PAIRED_SCHEMA="paired-role-v1"
TYPES={".csv",".json",".png",".wav",".zip",".glb"}
ADAPTERS={".csv":{"csvstructure"},".json":{"json"},".png":{"png"},".wav":{"wav"},".zip":{"zip"},".glb":{"glb","glbmeta"}}
def roles(spec,paths):
    try:return [[paths.index(path),kind] for kind,path in spec]
    except (ValueError,TypeError):return None
def valid_roles(rows,signature,mode=None):
    if not isinstance(rows,list) or not 2<=len(rows)<=6:return False
    if mode=="paired":
        import paired_goal068
        if len(rows)!=len(signature):return False
        if not all(isinstance(row,list) and len(row)==2 and type(row[0]) is int and row[0]==i and isinstance(row[1],str) and paired_goal068.compatible(row[1],"file"+signature[i]) for i,row in enumerate(rows)):return False
        return len({r[1] for r in rows})>=2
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
def label(t):
    if not isinstance(t,str):return None
    t=norm(t)
    return t if re.fullmatch(r"[a-z][a-z0-9 ]{1,35}",t) else None
def named(t):
    if not isinstance(t,str) or len(t)>1600:return None
    m=re.fullmatch(r"(?iu)(?:sprawd[źz](?: mi)? sposobem|wykonaj kontrol[ęe])\s+([^:]+):\s*(.+)",t.strip().rstrip(".!?"))
    return (label(m[1]),m[2]) if m else None
def name_action(t):
    if not isinstance(t,str):return None
    m=re.fullmatch(r"(?iu)(zapami[ęe]taj ten spos[oó]b jako|zapomnij nazwany spos[oó]b|zast[ąa]p nazwany spos[oó]b)\s*:?\s+(.+)",t.strip().rstrip(".!?"))
    return (("learn" if norm(m[1]).startswith("zapamietaj") else "replace" if norm(m[1]).startswith("zastap") else "forget"),label(m[2])) if m else None
def tail(t):
    if not isinstance(t,str) or len(t)>1600:return None
    pattern=r"(?iu)^(?:sprawd[źz](?: mi)? tak samo(?: pliki)?|sprawd[źz](?: mi)? w ten sam spos[oó]b(?: pliki)?|zr[oó]b t[ęe] sam[ąa] kontrol[ęe](?: dla)?|powt[oó]rz t[ęe] sam[ąa] kontrol[ęe](?: dla)?)\s+(.+)$"
    m=re.fullmatch(pattern,t.strip().rstrip(".!?"))
    return m[1] if m else None
def types(paths):return [PurePosixPath(p).suffix.lower() for p in paths]
def now():return int(time.time()*1000)
def verified_shape(row):
    if row.get("mode")!="paired":return set(row)=={"project","types","mode","verified_ms","steps"}
    if set(row)!={"project","types","mode","verified_ms","steps","schema","proof"}|({"name"} if "name" in row else set()) or row.get("schema")!=PAIRED_SCHEMA or ("name" in row and (not isinstance(row["name"],str) or label(row["name"])!=row["name"])):return False
    return row.get("proof")==digest({k:v for k,v in row.items() if k!="proof"})
def goal_for(row,paths):
    """Rebind an exact, previously verified role shape to fresh explicit paths."""
    import goal_flow068 as g
    if not isinstance(row,dict) or not verified_shape(row) or row.get("types")!=types(paths) or row.get("mode") not in MODES or not valid_roles(row.get("steps"),row["types"],row["mode"]):return None
    mode=row["mode"];formats=tuple(dict.fromkeys(row["types"]));targets=tuple(paths)
    goal=g.Goal(mode,targets,formats,paired=tuple(x[1] for x in row["steps"]) if mode=="paired" else ())
    spec=g.candidates(goal,targets)
    return goal if spec is not None and roles(spec,targets)==row["steps"] else None

def records(raw,clock):
    try:
        if not isinstance(raw,str) or len(raw)>10000:return []
        obj=json.loads(raw)
        if not isinstance(obj,dict) or set(obj)!={"version","rows"} or obj["version"]!=1 or not isinstance(obj["rows"],list) or len(obj["rows"])>LIMIT:return []
        rows=[];seen=set()
        for r in obj["rows"]:
            if not isinstance(r,dict) or not verified_shape(r):continue
            if not isinstance(r["project"],str) or not re.fullmatch(r"[a-f0-9]{64}",r["project"]) or not isinstance(r["types"],list) or not 2<=len(r["types"])<=6 or any(t not in TYPES for t in r["types"]) or r["mode"] not in MODES or not valid_roles(r["steps"],r["types"],r["mode"]) or type(r["verified_ms"])!=int or r["verified_ms"]<0 or not 0<=clock-r["verified_ms"]<=TTL:continue
            k=r["project"],r.get("name") or tuple(r["types"])
            if k in seen:return []
            seen.add(k);rows.append(r)
        return rows
    except (ValueError,TypeError,KeyError,RecursionError):return []
def encode(rows):return json.dumps({"version":1,"rows":rows},sort_keys=True,separators=(",",":"))
def select(raw,project,paths,clock,name=None):
    signature=types(paths)
    return next((r for r in records(raw,clock) if r["project"]==project and r["types"]==signature and r.get("name")==name),None)
def remember(raw,project,paths,mode,spec,clock,name=None):
    signature=types(paths);steps=roles(spec,paths)
    if not isinstance(project,str) or not re.fullmatch(r"[a-f0-9]{64}",project) or not 2<=len(signature)<=6 or any(t not in TYPES for t in signature) or mode not in MODES or not valid_roles(steps,signature,mode):return None
    rows=records(raw,clock)
    if name is not None:
        if label(name)!=name or mode!="paired" or any(r["project"]==project and r.get("name")==name for r in rows) or len(rows)>=LIMIT:return None
    else:rows=[r for r in rows if not(r["project"]==project and r["types"]==signature and "name" not in r)]
    row={"project":project,"types":signature,"mode":mode,"verified_ms":clock,"steps":steps}
    if name is not None:row["name"]=name
    if mode=="paired":row["schema"]=PAIRED_SCHEMA;row["proof"]=digest(row)
    if len(rows)>=LIMIT:return None
    return encode([row]+rows)
def forget(raw,project,clock):return encode([r for r in records(raw,clock) if r["project"]!=project])
def load(chat):
    row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(KEY,)).fetchone()
    return row[0] if row else ""
def save(chat,raw):
    with chat.db:chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(KEY,raw))
def row_for(chat,paths,name=None):return select(load(chat),chat.project_key(),paths,now(),name)
def forget_named(raw,project,name,clock):return encode([r for r in records(raw,clock) if not(r["project"]==project and r.get("name")==name and name is not None)])
def listing(raw,project,clock):
    rows=[r for r in records(raw,clock) if r["project"]==project and "name" in r]
    return "Nazwane sposoby sprawdzania: "+("; ".join(r["name"]+" ("+", ".join(t[1:].upper() for t in r["types"])+")" for r in rows) if rows else "brak")+". Wybierz nazwę i nowe pliki."

def fingerprint(row):return digest(row)

def replace_named(raw,project,paths,mode,spec,clock,name):
    """Replace only an existing verified named row with proof of the same role signature."""
    prior=select(raw,project,paths,clock,name)
    if not prior or mode!="paired" or prior["mode"]!="paired" or name is None:return None
    if roles(spec,paths)==prior["steps"]:return raw
    return remember(forget_named(raw,project,name,clock),project,paths,mode,spec,clock,name)
