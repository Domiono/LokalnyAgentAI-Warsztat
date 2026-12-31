"""Only fully indexed source rows from a canceled authorized public-read goal."""
import copy
import public_web,research_audit059 as audit,research_more054 as more,capture_time053,section_evidence066
KEY="interrupted_public068"
class Capture:
    def __init__(self,q):
        self.q=q;self.rows=[];self.seen=set()
    def remember(self,row):
        if len(self.rows)>=3 or not audit.quoted(row):return
        try:key=public_web.validate(row["url"])
        except (KeyError,ValueError,TypeError):return
        if key in self.seen:return
        # Exact safe source-and-index check, never preview snippets.
        if not audit._sources({"kind":"research","sources":[row["url"]],"read_sources":[row]}):return
        self.seen.add(key);self.rows.append(copy.deepcopy(row))
    def anchor(self):
        if not self.rows:return None
        a=more.anchor(self.q,[r["url"] for r in self.rows],self.rows)
        a[KEY]=True
        return a

def result(a):
    if not isinstance(a,dict) or a.get(KEY) is not True:return None,None
    rows=audit._sources(a)
    if not rows or len(rows)>3 or any(not audit.quoted(row) for _,row,_ in rows):return None,None
    out=["Odczyt przerwany. Zachowałem wyłącznie ukończone odczyty: "+str(len(rows))+". To niepełny research; nie rozstrzygam odpowiedzi."]
    for i,(_,row,_) in enumerate(rows,1):
        out.extend([f"[S{i}] {row['url']}",capture_time053.label(row)])
        h=section_evidence066.saved_label(row)
        if h:out.append(h)
        out.append("• „"+audit.quoted(row)[0]+"”")
    out.append("Nie wznawiam internetu sam. Możesz wrócić do zachowanych źródeł albo jawnie poprosić o kolejne źródła.")
    return "\n".join(out),a
