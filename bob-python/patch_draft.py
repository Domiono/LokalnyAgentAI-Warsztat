"""One private, local, review-only saved diagnosis proposal.
A resumed draft never grants approval. Restore uses current project + old bytes
and the exact previously validated proposed bytes, then Workspace.propose.
"""
import hashlib,json,re
from agent import MAX_FILE

def sha(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()

def validate(anchor,text):
    if not isinstance(anchor,dict) or anchor.get("kind")!="patch":return False
    if not all(isinstance(anchor.get(k),str) and re.fullmatch(r"[a-f0-9]{64}",anchor[k]) for k in ("project","old","new")):return False
    if not isinstance(anchor.get("path"),str) or not isinstance(anchor.get("proposal"),str):return False
    if not isinstance(text,str) or not 1<=len(text.encode("utf-8"))<=MAX_FILE:return False
    return sha(text)==anchor["new"] and sha(anchor["path"]+"\n"+text)[:12]==anchor["proposal"]

class DraftStore:
    def __init__(self,db):
        self.db=db
        db.execute("CREATE TABLE IF NOT EXISTS chat_patch_draft(slot INTEGER PRIMARY KEY CHECK(slot=1), anchor TEXT NOT NULL, content TEXT NOT NULL)")
    def stash(self,anchor,workspace):
        p=workspace.pending.get(anchor.get("proposal"))
        if p and p["path"]==anchor.get("path") and p["old"]==anchor.get("old") and validate(anchor,p["text"]):
            self.db.execute("INSERT OR REPLACE INTO chat_patch_draft VALUES(1,?,?)",(json.dumps(anchor,ensure_ascii=False),p["text"]))
    def load(self):
        row=self.db.execute("SELECT anchor,content FROM chat_patch_draft WHERE slot=1").fetchone()
        if not row:return None
        try:a=json.loads(row[0]);return (a,row[1]) if validate(a,row[1]) else None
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
            if sha(workspace.read(path))!=anchor["old"]:return False
            if any(i!=key and p["path"]==path for i,p in workspace.pending.items()):return False
            if any(path==r["path"] for group in workspace.groups.values() for r in group):return False
            p=workspace.pending.get(key)
            if p is not None:return p["path"]==path and p["old"]==anchor["old"] and p["text"]==text
            actual=workspace.propose(path,text)
            if actual["proposal"]!=key or workspace.pending[key]["old"]!=anchor["old"]:
                workspace.pending.pop(actual["proposal"],None);return False
            return True
        except (ValueError,OSError,SyntaxError,KeyError,TypeError):return False
