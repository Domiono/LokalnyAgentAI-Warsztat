"""Release an unused managed model on the single-threaded GUI server."""
from http.server import HTTPServer
import time
from managed_engine import ManagedEngine

IDLE_SECONDS=180

class IdleRelease:
    def __init__(self,clock=time.monotonic,idle_seconds=None):
        self.clock=clock;self.idle_seconds=IDLE_SECONDS if idle_seconds is None else idle_seconds
        self.manager=None;self.process=None;self.serial=None;self.last=0

    def after_request_or_tick(self,model):
        # service_actions runs AFTER a request, never inside model inference.
        # Only a child created/owned by this manager and in conversation mode
        # can be released. External model processes are never touched.
        now=self.clock()
        if not isinstance(model,ManagedEngine) or not model.is_ready() or model.active!=model.preferred:
            self.manager=None;self.process=None;self.serial=None
            return False
        if self.manager is not model or self.process is not model.proc or self.serial!=model.use_serial:
            self.manager=model;self.process=model.proc;self.serial=model.use_serial
            self.last=now
            return False
        if now-self.last<self.idle_seconds:return False
        try:model.stop()
        except (ValueError,OSError):
            # Don't repeatedly hammer a child that failed to exit; next call's
            # existing stop/wait guard remains authoritative.
            self.last=now
            return False
        self.manager=None;self.process=None;self.serial=None
        return True

class IdleHTTPServer(HTTPServer):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.idle_release=IdleRelease()
    def service_actions(self):
        state=getattr(self,"state",None)
        agent=getattr(state,"agent",None)
        if agent is not None:self.idle_release.after_request_or_tick(agent.model)
