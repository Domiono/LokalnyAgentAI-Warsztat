"""HOLD optional integration of existing authenticated bank with current State goal host.
No network/model/API route. Owner serializes calls and validates direct UI events.
"""
import secrets,time,sqlite3
import controller070 as d
from dataclasses import dataclass
import goal_contract068 as c
from bank070 import Bank,Bound,SelectApproval
from experience_ui070 import ExperienceUI

@dataclass(frozen=True)
class VerifiedMethod:
    bound:Bound
    checkpoint:str
    receipt_sha:str
@dataclass(frozen=True)
class CurrentCandidate:
    bound:Bound
    review_sha:str

class SessionBank(Bank):
    def __init__(self,*args,current,context,**kwargs):
        super().__init__(*args,**kwargs);self.current=current;self.context=context;self.guard=None
    def current_checkpoint(self,b):
        if self.guard is not None and self.context()!=self.guard:return None
        v=self.current()
        if self.guard is not None and self.context()!=self.guard:return None
        if type(v) is not VerifiedMethod or v.bound.chat is not b.chat or v.bound.plan!=b.plan:return None
        return v.checkpoint

class ExperienceState:
    """One-use challenges only in host session, not stored with lessons.
    Host adapters provide freshly authenticated current goal/ready review, scope generation,
    and explicit existing UI acceptance. No provider JSON can call this adapter.
    """
    def __init__(self,state,*,checkpoint_auth,bank_key,current,candidate,context,host_accept,enabled=False,now=time.monotonic,wall=time.time,bank_factory=None):
        self.state=state;self.enabled=enabled is True;self.current=current;self.candidate=candidate;self.context=context;self.accept=host_accept;self.now=now
        self.pending=None
        self.bank=None
        if self.enabled and checkpoint_auth is not None:
            try:
                if bank_factory is not None:self.bank=bank_factory(state.chat,checkpoint_auth,current=current,context=self._scope,clock=wall)
                elif bank_key is not None:self.bank=SessionBank(state.chat,checkpoint_auth,bank_key,current=current,context=self._scope,clock=wall)
            except (ValueError,OSError,sqlite3.Error):pass # unavailable, not empty
        self.ui=ExperienceUI(self.bank,enabled=self.enabled)
    def invalidate(self):
        self.pending=None
        self.ui=ExperienceUI(self.bank,enabled=self.enabled)
    def legacy(self,method,data):
        self.invalidate()
        return self.state.action(method,data)
    def _scope(self):
        value=self.context()
        if not isinstance(value,tuple) or len(value)!=3 or value[0]!=self.state.chat.project_key() or not all(isinstance(s,str) and s for s in value):raise ValueError("context")
        return value
    def _issue(self,kind,value):
        token=secrets.token_hex(16);self.pending=(kind,value,token,self._scope(),self.now())
        return token
    def _consume(self,kind,token,event):
        p=self.pending;self.pending=None # single use even invalid event
        try:
            if not self.enabled or p is None or p[0]!=kind or p[2]!=token or p[3]!=self._scope() or not 0<=self.now()-p[4]<=30:return None
            if self.accept(event,kind,token) is not True or p[3]!=self._scope():return None
            return p[1]
        except (ValueError,TypeError,KeyError,AttributeError,OSError,sqlite3.Error):return None
    def offer(self):
        self.invalidate()
        try:
            if not self.enabled or self.bank is None:return None
            v=self.current()
            if type(v) is not VerifiedMethod or not c.HEX.fullmatch(v.receipt_sha):return None
            m=self.ui.offer(v.bound,v.checkpoint)
            if not m:return None
            return {**m,"challenge":self._issue("learn",(d.copy(v.bound.plan),v.checkpoint,v.receipt_sha))}
        except (ValueError,TypeError,KeyError,AttributeError,OSError,sqlite3.Error):self.invalidate();return None
    def learn(self,token,event):
        guard=self.pending[3] if self.pending else None
        p=self._consume("learn",token,event)
        if p is None:self.invalidate();return None
        try:
            v=self.current()
            if type(v) is not VerifiedMethod or (v.bound.plan,v.checkpoint,v.receipt_sha)!=p:return None
            self.bank.guard=guard
            return self.ui.learn(confirmed=True)
        except (ValueError,TypeError,KeyError,AttributeError,OSError,sqlite3.Error):return None
        finally:
            if self.bank:self.bank.guard=None
            self.invalidate()
    def list(self):
        self.invalidate()
        m=self.ui.list()
        if m["state"]!="ready" or not m["rows"]:return m
        try:return {**m,"challenge":self._issue("manage",tuple(r["id"] for r in m["rows"]))}
        except (ValueError,TypeError,KeyError,AttributeError,OSError,sqlite3.Error):self.invalidate();return {"state":"unavailable","rows":[]}
    def manage(self,token,id,action,event):
        # The trusted control validates exact action and id as part of the device
        # event; the challenge alone is never authorization.
        # Consume specific host event before any bank write.
        p=self._consume("manage",token,(event,id,action))
        if p is None:self.invalidate();return False
        try:return id in p and self.ui.manage(id,action,confirmed=True)
        finally:self.invalidate()
    def suggest(self):
        self.invalidate()
        try:
            if not self.enabled or self.bank is None:return None
            current=self.candidate()
            if type(current) is not CurrentCandidate or not c.HEX.fullmatch(current.review_sha):return None
            p=self.bank.preview(current.bound)
            if not p:return None
            return {"state":"advisory_only","receipt_id":p.receipt_id,"challenge":self._issue("select",(p,current.review_sha)),"text":"W tym projekcie jest zapamiętana podobna sprawdzona metoda. Możesz ją wybrać jako wskazówkę; aktualne pliki trzeba sprawdzić od nowa."}
        except (ValueError,TypeError,KeyError,AttributeError,OSError,sqlite3.Error):self.invalidate();return None
    def select(self,token,event):
        x=self._consume("select",token,event)
        if x is None:self.invalidate();return False
        p,sha=x
        try:
            current=self.candidate()
            return type(current) is CurrentCandidate and current.review_sha==sha and self.bank.confirm(current.bound,p,SelectApproval(p.receipt_id,p.project,p.execution_sha))
        except (ValueError,TypeError,KeyError,AttributeError,OSError,sqlite3.Error):return False
        finally:self.invalidate()
