import json,sys,hashlib,tempfile,os,socket,urllib.request
from pathlib import Path
from unittest.mock import patch
from contextlib import ExitStack
from agent import Workspace,Memory
import gui,web_search,public_web
from conversation_failure070 import TextResponseInvalid
HERE=Path(__file__).parent
raw=(HERE/'locked.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=="2b9f106f15df8dc84222ebceb2a9c1ba80a5af8ef818865878fb48870b97959f"
class Model:
 def __init__(self):self.calls=[]
 def write_text(self,messages):self.calls.append(messages);raise TextResponseInvalid("Model osiągnął limit przed dokończeniem tekstu. Poproś o krótszą odpowiedź.")
 def complete(self,*a,**kw):self.calls.append("complete");raise TextResponseInvalid("Model osiągnął limit przed dokończeniem tekstu. Poproś o krótszą odpowiedź.")
def run(c):
 with tempfile.TemporaryDirectory() as td, ExitStack() as stack:
  root=Path(td);project=root/"project";project.mkdir();(project/"keep.txt").write_bytes(b"untouched")
  model=Model();m=Memory(root/"chat.sqlite");st=gui.State(Workspace(project),m,model)
  events=[]
  def denied(*a,**kw):events.append("network");raise OSError("synthetic transport denied")
  stack.enter_context(patch("chat_agent.preview_mode",return_value=True))
  for mod,name in [(web_search,"search"),(public_web,"read_url"),(socket,"getaddrinfo"),(socket.socket,"connect"),(urllib.request,"urlopen")]:stack.enter_context(patch.object(mod,name,denied))
  a=st.action("chat_send",{"text":c["goal"]});initial_anchor=st.chat.last_anchor();initial_calls=len(model.calls)
  if c["id"]=="G03":m.db.close();m=Memory(root/"chat.sqlite");st=gui.State(Workspace(project),m,model)
  if c["id"]=="G05":
   other=root/"other";other.mkdir();m.db.close();m=Memory(root/"chat.sqlite");st=gui.State(Workspace(other),m,model)
  if c["id"]=="G06":st.chat.clear()
  before=len(model.calls);follow=[]
  for t in c["follows"]:
   r=st.action("chat_send",{"text":t});follow.append({"text":t,"answer":r["answer"],"anchor":st.chat.last_anchor(),"has_media":bool(r.get("model_archive")) or bool(r["history"][-1].get("has_archive"))})
  assert (project/"keep.txt").read_bytes()==b"untouched"
  calls=len(model.calls)-before;goal=c["goal"];out=c["expect"]
  if out.startswith("same_unmet"):passed=all(goal in r["answer"] and "Nie powstał model" in r["answer"] and not r["has_media"] for r in follow) and calls==0 and not events
  elif out in ("scope_switch_hold","history_reset_hold","old_interruption_hold"):passed=calls==0 and not events and all(goal not in r["answer"] and not r["has_media"] for r in follow)
  elif out in ("new_topic","quoted_new_topic"):passed=(calls>=1 or len(events)>0) and all(goal not in r["answer"] for r in follow)
  else:passed=not events and all(r["has_media"] and goal not in r["answer"] for r in follow)
  # No new options/table beyond existing State baseline; anchor contains no raw goal.
  if initial_anchor and "unmet_goal073" in initial_anchor:assert goal not in json.dumps(initial_anchor,ensure_ascii=False)
  record={"id":c["id"],"expected":out,"pass":passed,"initial_answer":a["answer"],"initial_anchor":initial_anchor,"initial_calls":initial_calls,"followups":follow,"follow_model_calls":calls,"transport":events,"project_unmodified":True}
  m.db.close();return record
rows=[run(c) for c in json.loads(raw)["cases"]]
print(json.dumps({"rows":rows,"pass":sum(x["pass"] for x in rows),"total":len(rows),"actual_model_inference":False},ensure_ascii=False,indent=2))
