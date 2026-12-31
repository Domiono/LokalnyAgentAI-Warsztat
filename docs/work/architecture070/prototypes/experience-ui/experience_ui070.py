"""HOLD host-side view model for the authenticated experience bank; no routes."""
from dataclasses import dataclass
import sqlite3
import controller070 as d
import goal_contract068 as c
from bank070 import Bound, TeachApproval, role_shape, digest_raw

@dataclass(frozen=True)
class Card:
    id:str
    created:int
    expires:int
    status:str

class ExperienceUI:
    """One host-owned session per selected project; drop on navigation/scope switch.
    No untrusted JSON can instantiate a consent or identify a stored operation.
    """
    def __init__(self, bank, *, enabled=False):
        self.bank=bank if enabled is True else None
        self.enabled=enabled is True
        self._view=None
        self._consent=None
    def _scope(self):
        project=self.bank.chat.project_key()
        if not isinstance(project,str) or not c.HEX.fullmatch(project):raise ValueError("project")
        return project
    def list(self):
        self._view=None;self._consent=None
        if not self.enabled:return {"state":"disabled","rows":[]}
        try:
            project=self._scope()
            raw,obj=self.bank._load(allow_empty=True)
            now=int(self.bank.clock())
            cards=[]
            for r in obj["rows"]:
                if r["project"]!=project:continue
                status="revoked" if r["revoked"] else "clock" if now<r["created"] else "expired" if now>=r["expires"] else "active"
                cards.append(Card(r["id"],r["created"],r["expires"],status))
            if self._scope()!=project or self.bank._raw()!=raw:raise ValueError("changed")
            self._view=(project,raw,tuple(cards))
            return {"state":"ready","rows":[vars(x).copy() for x in cards]}
        except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError,sqlite3.Error):
            return {"state":"unavailable","rows":[]}
    def manage(self,id,action,*,confirmed=False):
        old=self._view;self._view=None;self._consent=None
        if not self.enabled or confirmed is not True or old is None or action not in ("revoke","delete"):return False
        try:
            project,raw,cards=old
            if self._scope()!=project or self.bank._raw()!=raw or not any(x.id==id for x in cards):return False
            actual,obj=self.bank._load()
            if actual!=raw:return False
            hit=[r for r in obj["rows"] if r["project"]==project and r["id"]==id]
            if len(hit)!=1:return False
            if action=="revoke":
                if hit[0]["revoked"]:return False
                hit[0]["revoked"]=True
            else:obj["rows"].remove(hit[0])
            if self._scope()!=project:return False
            self.bank._save(raw,obj)
            return True
        except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError,sqlite3.Error):return False
    def offer(self,b,checkpoint):
        self._consent=None;self._view=None
        if not self.enabled:return None
        try:
            if type(b) is not Bound or b.chat is not self.bank.chat or self._scope()!=b.plan["contract"]["project"]:return None
            self.bank._load(allow_empty=True)
            row=d.read_state(checkpoint,b.plan,b.registry,self.bank.checkpoint_auth)
            if row["phase"]!="done" or any(r["status"]!="verified" for r in row["steps"]):return None
            if d.Store(self.bank.chat,self.bank.checkpoint_auth).load()!=checkpoint:return None
            shape=role_shape(b)
            self._consent=(b,checkpoint,shape,TeachApproval(self._scope(),b.plan["execution_sha"],digest_raw(checkpoint)))
            return {"state":"confirm","reads":sum(s["tool"]!="inspect_receipt" for s in b.plan["contract"]["steps"]),"checks":sum(s["tool"]=="inspect_receipt" for s in b.plan["contract"]["steps"]),"retention_days":30}
        except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError,sqlite3.Error):return None
    def learn(self,*,confirmed=False):
        consent=self._consent;self._consent=None
        if not self.enabled or confirmed is not True or consent is None:return None
        try:
            b,checkpoint,shape,approval=consent
            if self._scope()!=approval.project or role_shape(b)!=shape:return None
            return self.bank.teach(b,checkpoint,approval)
        except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError,sqlite3.Error):return None
