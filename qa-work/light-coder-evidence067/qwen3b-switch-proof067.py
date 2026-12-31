import os,sys,time,json,ast,tempfile,subprocess,threading,hashlib
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/"bob-python"))
from managed_engine import ManagedEngine
from agent import Agent,Workspace,Memory
from model_profiles import PROFILES
root=Path.cwd()
engine=(root/"../../../batch065/parallel/creativity/.eval/runtime/llama-b13368/llama-server").resolve()
weights={k:(root/rel).resolve() for k,rel in {"bielik15":"../../../batch065/parallel/creativity/.eval/bielik-15b-chat.gguf","3":"../../../batch065/parallel/conversation/.eval/qwen-coder-3b.gguf"}.items()}
report={}
with tempfile.TemporaryDirectory(dir=root/".eval",prefix="switch067-") as td:
 d=Path(td);procs=[];cmds=[];peaks={};done=threading.Event()
 for k,src in weights.items():
  expected=PROFILES[k]
  # hardlink existing pinned file read-only; no bytes copied or modified
  target=d/expected.filename;os.link(src,target);assert target.samefile(src)
  with target.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==expected.sha
 def spawn(cmd,**kw):
  assert all(p.poll() is not None for p in procs),"overlap"
  env={**os.environ,"LD_LIBRARY_PATH":str(engine.parent)}
  p=subprocess.Popen(cmd,**kw,env=env);procs.append(p);cmds.append(cmd);peaks[p.pid]=0;return p
 def monitor():
  while not done.wait(.1):
   for p in list(procs):
    if p.poll() is not None:continue
    try:
     for line in Path(f"/proc/{p.pid}/status").read_text().splitlines():
      if line.startswith("VmRSS:"):peaks[p.pid]=max(peaks[p.pid],int(line.split()[1])*1024)
    except FileNotFoundError:pass
 t=threading.Thread(target=monitor);t.start()
 m=ManagedEngine(engine,d/PROFILES["bielik15"].filename,ram=lambda:5*1024**3,spawn=spawn,logdir=d)
 try:
  begin=time.monotonic();m.ensure();assert m.active==m.preferred and m.is_ready()
  assert os.environ["LOCAL_AGENT_MODEL_MODE"]=="bielik_chat_preview"
  timings=[round(time.monotonic()-begin,3)]
  project=d/"project";project.mkdir();f=project/"example.py";original="def label(name):\n    return name.upper()\n";f.write_text(original)
  w=Workspace(project);memory=Memory(str(d/"memory.sqlite"))
  begin=time.monotonic()
  with m.coding() as coder:
   assert m.active.name==PROFILES["3"].filename and "LOCAL_AGENT_MODEL_MODE" not in os.environ
   assert cmds[-1][cmds[-1].index("-c")+1]=="3072" and cmds[-1][cmds[-1].index("-b")+1]=="128"
   agent=Agent(w,memory,coder,False);answer=agent.run("Zmień plik example.py: funkcja label ma zwracać nazwę małymi literami. Zachowaj nazwę funkcji.")
   assert len(w.pending)==1,answer
   proposal=next(iter(w.pending.values()))
   assert ast.dump(ast.parse(proposal["text"]))==ast.dump(ast.parse("def label(name):\n    return name.lower()\n"))
   assert f.read_text()==original,"unapproved write"
  timings.append(round(time.monotonic()-begin,3))
  assert m.proc is None and m.active is None and os.environ["LOCAL_AGENT_MODEL_MODE"]=="bielik_chat_preview"
  begin=time.monotonic();m.ensure();timings.append(round(time.monotonic()-begin,3))
  assert m.active==m.preferred and m.is_ready() and os.environ["LOCAL_AGENT_MODEL_MODE"]=="bielik_chat_preview"
  report={"models":[Path(c[c.index("-m")+1]).name for c in cmds],"peak_process_RSS_GiB":[round(peaks[p.pid]/1024**3,3) for p in procs],"timings_s":timings,"proposal":proposal["text"],"answer":answer,"original_unchanged":f.read_text()==original,"profiles_restored":True}
  memory.db.close()
 finally:
  m.stop();done.set();t.join()
  assert all(p.poll() is not None for p in procs)
  report["all_processes_exited"]=True
(root/".eval/qwen3b-switch-proof067.json").write_text(json.dumps(report,indent=2))
print(report)
