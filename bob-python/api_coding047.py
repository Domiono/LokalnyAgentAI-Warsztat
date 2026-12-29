"""Local actual localhost API + subprocess fixture when Chromium unavailable."""
import ast,os,sys,subprocess,tempfile,json,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
tree=ast.parse((ROOT/"browser_coding047.py").read_text())
script=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="script" for t in n.targets))
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,'-c',script],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1];base,token=url.split("#")
  def call(name,body):
   req=urllib.request.Request(base+"api/"+name,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token})
   with urllib.request.urlopen(req,timeout=60) as r:
    if name=="chat_stream":
     events=[json.loads(line) for line in r.read().decode().splitlines()]
     assert not any("error" in x for x in events),events
     return next(x["result"] for x in events if "result" in x)
    return json.load(r)
  a=call("chat_stream",{"text":"Cześć, jak się masz?"});assert "QA-ROZMOWA" in a["answer"],a
  a=call("chat_stream",{"text":"Po puszczeniu gazu auto dalej jedzie. Znajdź w tej próbce przyczynę i pokaż poprawkę, nic jeszcze nie zapisuj."})
  assert "speed = move_toward" in a["answer"] and len(a["proposals"])==1,a
  a=call("chat_stream",{"text":"Co się zmieniło? Wyjaśnij krótko."})
  assert "speed = move_toward" in a["answer"] and "czeka" in a["answer"],a
  a=call("chat_stream",{"text":"Opowiedz mi krótką bajkę o sówce"});assert "QA-ROZMOWA" in a["answer"],a
  assert call("close",{})["closed"]
  stdout,stderr=p.communicate(timeout=20)
  assert p.returncode==0 and "ALL_ENGINES_STOPPED; PROJECT_UNCHANGED" in stdout,(stdout,stderr)
  trace=[json.loads(line) for line in (d/"trace.jsonl").read_text().splitlines()]
  starts=[e["model"] for e in trace if e["event"]=="start"]
  assert starts==["bielik-15b-chat.gguf","qwen-coder-7b.gguf","bielik-15b-chat.gguf"],trace
  print("PASS localhost API with real subprocess lifecycle, mocked model responses. No simultaneous engines; source unchanged.",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
