"""Adapter to exact shared ReadPilot. No natural-language authority or new route."""
import hashlib
import goal_contract068 as c
from bank070 import Bound,role_shape
from experience_state070 import ExperienceState,VerifiedMethod,CurrentCandidate
from read_pilot070 import Hold

class ReadExperience:
    def __init__(self,pilot,bank_key,*,host_generation,host_accept,enabled=False,**clock):
        self.pilot=pilot;self.host_generation=host_generation
        self.state=ExperienceState(pilot.state,checkpoint_auth=getattr(pilot,"run_auth",None),bank_key=bank_key,
            current=self.current,candidate=self.candidate,context=self.context,host_accept=host_accept,enabled=enabled is True and pilot.enabled is True,**clock)
    def context(self):
        chat=self.pilot.chat;latest=self.pilot.latest()
        # Hash only inside host session. Do not expose user message or path.
        return (chat.project_key(),str(self.host_generation()),c.digest([str(chat.browser_epoch068),list(latest) if latest else []]))
    def current(self):
        try:
            if self.pilot.busy or self.pilot.signal.is_set():return None
            receipt=self.pilot.verified_receipt(explicit_event=True)
            signed,row=self.pilot.load()
            if row!=receipt["scope"]:return None
            p,reg=self.pilot.current(row,True)
            if p!=receipt["plan"]:return None
            raw=self.pilot.runstore(row).load()
            # Exact published assistant message, not merely claimed anchor hash.
            view=self.pilot._view(row,receipt["result"],True)
            latest=self.pilot.latest();a=self.pilot.chat.last_anchor()
            if not latest or latest[0]!=row["turn"]+1 or latest[1]!="assistant" or latest[2]!=view["answer"] or not a or a.get("kind")!="local_read_pilot070" or a.get("project")!=row["project"] or a.get("session")!=row["session"] or a.get("receipt_sha")!=receipt["receipt_sha"] or a.get("status")!="verified" or a.get("execution_sha")!=row["execution_sha"]:return None
            # Existing role schema covers exact typed read/criterion plan (same indexed
            # source, tool, metric, relation and literal values; no paths in digest).
            b=Bound(p,reg,self.pilot.chat);role_shape(b)
            if self.pilot.store().load()!=signed or self.pilot.runstore(row).load()!=raw:return None
            return VerifiedMethod(b,raw,receipt["receipt_sha"])
        except (ValueError,TypeError,KeyError,AttributeError,OSError):return None
    def candidate(self):
        try:
            if self.pilot.busy or not self.pilot.pending:return None
            token,row=self.pilot.pending;signed=self.pilot.auth.open(token)
            if signed.get("row")!=row or self.pilot.now()>signed.get("expires",0):return None
            p,reg=self.pilot.current(row)
            b=Bound(p,reg,self.pilot.chat);role_shape(b)
            return CurrentCandidate(b,hashlib.sha256(token.encode()).hexdigest())
        except (ValueError,TypeError,KeyError,AttributeError,OSError):return None
    def legacy(self,method,data):
        self.state.invalidate()
        return self.pilot.legacy(method,data)
    def close(self):
        self.state.invalidate()
