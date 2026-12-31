"""Disposable lifecycle fixture: real child processes, tiny model files, synthetic inference.
Never use with real model files. Actual process lifetime and call counts are measured;
no assertion about GGUF allocation size, response quality or target-device latency.
"""
import os
import subprocess
import sys
import time
from pathlib import Path
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from managed_engine import ManagedEngine
from model_profiles import PROFILES, ModelProfile
import hashlib

class Client:
    def write_text(self, messages):
        return "QA odpowiedź rozmowy."
    def edit_file(self,path,original,task,lessons,error):
        if path != "qa_source.py" or original != "value = 1\n":
            raise ValueError("Unexpected synthetic test")
        return "value = 5\n"

class Fixture:
    def __init__(self, base):
        self.base=Path(base)
        self.old=dict(os.environ)
        self.launches=[]
        self.profile=None
        self.manager=None
        self.state=None

    def __enter__(self):
        root=self.base
        project=root/"project";project.mkdir()
        (project/"qa_source.py").write_text("value = 1\n",encoding="utf-8")
        exe=root/"test-cpu";exe.write_bytes(b"fixture")
        chat=root/PROFILES["bielik15"].filename;chat.write_bytes(b"qa-chat")
        code=root/PROFILES["code4"].filename;code.write_bytes(b"qa-code")
        profile=PROFILES["code4"]
        self.profile=patch.dict(PROFILES,{"code4":ModelProfile(profile.label,profile.filename,profile.url,7,hashlib.sha256(b"qa-code").hexdigest())})
        self.profile.start()
        def spawn(command, **kwargs):
            if self.launches and self.launches[-1][1].poll() is None:
                raise AssertionError("Previous process still resident")
            start=time.monotonic()
            proc=subprocess.Popen([sys.executable,"-c","import time; time.sleep(120)"],**kwargs)
            self.launches.append((Path(command[2]).name,proc,start))
            return proc
        self.manager=ManagedEngine(exe,chat,ram=lambda:10*1024**3,spawn=spawn,health=lambda p,k:True,client=lambda p:Client(),logdir=root)
        self.state=State(Workspace(project),Memory(":memory:"),self.manager)
        # Start an already-selected conversation profile first.
        self.manager.ensure()
        return self

    def coding_done(self):
        assert len(self.launches)==2, self.launches
        assert all(p.poll() is not None for _,p,_ in self.launches)
        assert self.manager.proc is None and self.manager.active is None
        assert "LOCAL_AGENT_API_KEY" not in os.environ
        assert os.environ["LOCAL_AGENT_MODEL_MODE"]=="bielik_chat_preview"
        assert (self.base/"project/qa_source.py").read_text(encoding="utf8")=="value = 1\n"
        assert self.state.w.pending

    def resumed(self):
        assert len(self.launches)==3
        assert self.launches[-1][0]==PROFILES["bielik15"].filename
        assert self.launches[-1][1].poll() is None
        assert self.manager.active==self.manager.preferred

    def __exit__(self,*args):
        try:
            if self.manager:self.manager.stop()
            if self.state:self.state.m.db.close()
        finally:
            if self.profile:self.profile.stop()
            os.environ.clear(); os.environ.update(self.old)
