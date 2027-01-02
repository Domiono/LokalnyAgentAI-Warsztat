"""One private, local, review-only saved diagnosis proposal.
A resumed draft never grants approval. Restore uses current project + old bytes
and the exact previously validated proposed bytes, then Workspace.propose.
"""
import hashlib,json,re
from agent import MAX_FILE

EXACT_KEY="exact_old079"
EXACT_FLAG="exact_draft079"
WIRE_KIND="exact_patch_draft079"
WIRE_FIELDS=frozenset(("kind","project","path","old","new","proposal","case",EXACT_KEY))

def encode_anchor(anchor):
    if isinstance(anchor,dict) and EXACT_KEY in anchor and anchor.get("kind")=="patch":
        return {**anchor,"kind":WIRE_KIND}
    return anchor

def decode_anchor(anchor):
    # The old 0.78 reader requires kind=patch, so this versioned on-disk
    # discriminator is deliberately incompatible with its restore path.
    if not isinstance(anchor,dict):return anchor
    if anchor.get("kind")==WIRE_KIND:
        if set(anchor)!=WIRE_FIELDS or anchor.get("case") is not None or not isinstance(anchor.get(EXACT_KEY),str) or not re.fullmatch(r"[a-f0-9]{64}",anchor[EXACT_KEY]):return None
        return {**anchor,"kind":"patch"}
    if EXACT_KEY in anchor:return None
    return anchor
EXACT_FIELDS=frozenset(("path","old","text","exact_old"))

def sha(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()

def validate(anchor,text):
    if not isinstance(anchor,dict) or anchor.get("kind")!="patch":return False
    if not all(isinstance(anchor.get(k),str) and re.fullmatch(r"[a-f0-9]{64}",anchor[k]) for k in ("project","old","new")):return False
    if not isinstance(anchor.get("path"),str) or not isinstance(anchor.get("proposal"),str):return False
    if EXACT_KEY in anchor and (type(anchor[EXACT_KEY]) is not str or not re.fullmatch(r"[a-f0-9]{64}",anchor[EXACT_KEY])):return False
    if not isinstance(text,str) or not 1<=len(text.encode("utf-8"))<=MAX_FILE:return False
    return sha(text)==anchor["new"] and sha(anchor["path"]+"\n"+text)[:12]==anchor["proposal"]

def exact_pending(anchor,p,*,unmarked=False):
    """Only simple exact existing-file proposals; never serialize other tool constraints."""
    if not isinstance(p,dict):return False
    if not (set(p)==EXACT_FIELDS|{EXACT_FLAG} and p[EXACT_FLAG] is True or unmarked and set(p)==EXACT_FIELDS):return False
    return p["path"]==anchor.get("path") and p["old"]==anchor.get("old") and p["exact_old"]==anchor.get(EXACT_KEY) and validate(anchor,p["text"])

def exact_source(workspace,anchor):
    from project_audit052 import read_bytes
    raw=read_bytes(workspace,anchor["path"])
    return hashlib.sha256(raw).hexdigest()==anchor[EXACT_KEY] and sha(raw.decode("utf-8").replace("\r\n","\n").replace("\r","\n"))==anchor["old"]

class DraftStore:
    def __init__(self,db):
        self.db=db
        db.execute("CREATE TABLE IF NOT EXISTS chat_patch_draft(slot INTEGER PRIMARY KEY CHECK(slot=1), anchor TEXT NOT NULL, content TEXT NOT NULL)")
    def stash(self,anchor,workspace):
        p=workspace.pending.get(anchor.get("proposal"))
        saved=self.load()
        # A legacy anchor must not replace a guarded exact draft or strip its
        # marker. Explicit exact revision has already revalidated old owner.
        if EXACT_KEY not in anchor and (p and p.get(EXACT_FLAG) is True or saved and EXACT_KEY in saved[0]):return
        if EXACT_KEY in anchor and (workspace.groups or set(workspace.pending)!={anchor.get("proposal")} or not exact_pending(anchor,p)):return
        if p and p["path"]==anchor.get("path") and p["old"]==anchor.get("old") and validate(anchor,p["text"]):
            self.db.execute("INSERT OR REPLACE INTO chat_patch_draft VALUES(1,?,?)",(json.dumps(encode_anchor(anchor),ensure_ascii=False),p["text"]))
    def load(self):
        row=self.db.execute("SELECT anchor,content FROM chat_patch_draft WHERE slot=1").fetchone()
        if not row:return None
        try:a=decode_anchor(json.loads(row[0]));return (a,row[1]) if validate(a,row[1]) else None
        except (ValueError,TypeError,UnicodeError):return None
    def forget(self,key=None):
        d=self.load()
        if key is None or (d and d[0]["proposal"]==key):
            self.db.execute("DELETE FROM chat_patch_draft")
    def restore(self,anchor,workspace,project):
        draft=self.load()
        if not draft or draft[0]!=anchor or anchor["project"]!=project:return False
        path=anchor["path"];text=draft[1];key=anchor["proposal"]
        try:
            exact=EXACT_KEY in anchor
            if exact and (workspace.groups or set(workspace.pending)-{key} or not exact_source(workspace,anchor)):return False
            if sha(workspace.read(path))!=anchor["old"]:return False
            if any(i!=key and p["path"]==path for i,p in workspace.pending.items()):return False
            if any(path==r["path"] for group in workspace.groups.values() for r in group):return False
            p=workspace.pending.get(key)
            if p is not None:return exact_pending(anchor,p) if exact else p["path"]==path and p["old"]==anchor["old"] and p["text"]==text
            actual=workspace.propose(path,text,expected=anchor["old"]) if exact else workspace.propose(path,text)
            if actual["proposal"]!=key or workspace.pending[key]["old"]!=anchor["old"]:
                workspace.pending.pop(actual["proposal"],None);return False
            if exact:
                try:
                    if not exact_source(workspace,anchor):raise ValueError("source changed")
                    workspace.pending[key]["exact_old"]=anchor[EXACT_KEY]
                    workspace.pending[key][EXACT_FLAG]=True
                    if not exact_pending(anchor,workspace.pending[key]):raise ValueError("proposal changed")
                except (ValueError,OSError,UnicodeError,TypeError,KeyError):
                    workspace.pending.pop(key,None);return False
            return True
        except (ValueError,OSError,SyntaxError,KeyError,TypeError,UnicodeError):return False
