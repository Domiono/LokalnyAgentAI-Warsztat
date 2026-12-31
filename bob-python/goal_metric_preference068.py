"""Small, local advisory preference learned only from verified contrast correction.
No original text, filename, content, result, tool authority or model training.
"""
import json,re,time
from natural_chat import fold
KEY="goal_metric_preference068"
LIMIT=24
TTL=30*24*60*60*1000
LABEL={"dimensions":"wymiary lokalnych siatek","metadata":"rozmiar zapisanych plików i metadane"}
def now():return int(time.time()*1000)
def group(formats):
    f=set(formats)
    return "glb" if f=={".glb"} else "glb+png" if f=={".glb",".png"} else None
def phrase(value):
    t=" ".join(value.strip(" ,.?!").split())
    if re.fullmatch(r"(?:rozmiar|wielkosc)(?: zapisanego)? pliku(?: na dysku)?|rozmiar zapisanych plikow|wielkosc (?:plikow )?na dysku|ile (?:plik|pliki) zajm(?:uje|uja)(?: na dysku)?|liczba bajtow(?: pliku)?|metadane(?: (?:pliku|plikow))?",t):return "metadata"
    if re.fullmatch(r"wymiary(?: (?:modelu|modeli|siatki|siatek|lokalnych siatek|obrazu|obrazow))?|szerokosc i wysokosc(?: (?:modelu|obrazu))?",t):return "dimensions"
    return None
def contrast(text):
    if not isinstance(text,str) or len(text)>150:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    m=re.fullmatch(r"(?:nie[, ]+)?chodzi(?:lo)? mi o (.+?)\s*[, ]+(?:a )?nie(?: o)? (.+)",t)
    if m:a,b=phrase(m[1]),phrase(m[2])
    else:
        m=re.fullmatch(r"nie chodzi(?:lo)?(?: mi)? o (.+?)\s*[, ]+(?:tylko|lecz) (?:o )?(.+)",t)
        if not m:return None
        a,b=phrase(m[2]),phrase(m[1])
    return a if a and b and a!=b else None
def correction_like(text):
    if not isinstance(text,str) or len(text)>150:return False
    t=fold(text)
    return bool(re.match(r"^nie[, ]+chodzi",t) or re.match(r"^chodzi(?:lo)? mi o ",t) and re.search(r"[, ](?:a )?nie(?: |$)",t))
def records(raw,clock):
    try:
        if not isinstance(raw,str) or len(raw)>10000:return []
        obj=json.loads(raw)
        if not isinstance(obj,dict) or obj.get("version")!=1 or set(obj)!={"version","rows"} or not isinstance(obj["rows"],list) or len(obj["rows"])>LIMIT:return []
        rows=[];seen=set()
        for row in obj["rows"]:
            if not isinstance(row,dict) or set(row)!={"project","group","mode","verified_ms"}:continue
            if not isinstance(row["project"],str) or not re.fullmatch(r"[a-f0-9]{64}",row["project"]) or row["group"] not in ("glb","glb+png") or row["mode"] not in LABEL or type(row["verified_ms"])!=int or row["verified_ms"]<0 or not 0<=clock-row["verified_ms"]<=TTL:continue
            key=row["project"],row["group"]
            if key in seen:return []
            seen.add(key);rows.append(row)
        return rows
    except (ValueError,TypeError,KeyError,RecursionError):return []
def encode(rows):return json.dumps({"version":1,"rows":rows},sort_keys=True,separators=(",",":"))
def recommend(raw,project,formats,options,clock):
    g=group(formats)
    if not g:return None
    for row in records(raw,clock):
        if row["project"]==project and row["group"]==g and row["mode"] in options:return row["mode"]
    return None
def remember(raw,project,formats,mode,clock):
    g=group(formats)
    if not g or mode not in LABEL or not re.fullmatch(r"[a-f0-9]{64}",project):return None
    rows=[r for r in records(raw,clock) if (r["project"],r["group"])!=(project,g)]
    return encode([{"project":project,"group":g,"mode":mode,"verified_ms":clock}]+rows[:LIMIT-1])
def forget(raw,project,clock):
    return encode([r for r in records(raw,clock) if r["project"]!=project])
def load(chat):
    row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(KEY,)).fetchone()
    return row[0] if row else ""
def save(chat,raw):
    with chat.db:chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(KEY,raw))
def advice(chat,formats,options):
    mode=recommend(load(chat),chat.project_key(),formats,options,now())
    return (" W tym projekcie poprzednim razem doprecyzowałeś: "+LABEL[mode]+". Proponuję tę opcję, ale czekam na Twój wybór.") if mode else ""
