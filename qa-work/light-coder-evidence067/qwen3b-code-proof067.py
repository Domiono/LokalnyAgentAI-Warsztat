import os,sys,time,json,ast,subprocess,socket,secrets,hashlib,threading,http.client
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/"bob-python"))
from agent import LocalModel
from structured_context066 import activate,deactivate
from model_profiles import PROFILES
root=Path.cwd()
engine=(root/"../../../batch065/parallel/creativity/.eval/runtime/llama-b13368/llama-server").resolve()
weight=(root/"../../../batch065/parallel/conversation/.eval/qwen-coder-3b.gguf").resolve()
profile=PROFILES["3"]
with weight.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
assert h==profile.sha and weight.stat().st_size==profile.size
with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
key=secrets.token_urlsafe(32);os.environ["LOCAL_AGENT_API_KEY"]=key
env={**os.environ,"LD_LIBRARY_PATH":str(engine.parent)}
results=[];peak=[0];done=threading.Event()
cmd=[str(engine),"-m",str(weight),"--host","127.0.0.1","--port",str(port),"-c","3072","-t","4","--parallel","1","--jinja","--no-ui","--api-key",key,"-b","128","-ub","128","-ngl","0"]
with (root/".eval/qwen3b-code-proof067-engine.log").open("w") as log:
 p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=env)
 def monitor():
  while not done.wait(.1):
   try:
    for line in Path(f"/proc/{p.pid}/status").read_text().splitlines():
     if line.startswith("VmRSS:"):peak[0]=max(peak[0],int(line.split()[1])*1024)
   except FileNotFoundError:pass
 t=threading.Thread(target=monitor);t.start();begin=time.monotonic()
 owner=object()
 try:
  model=LocalModel(port)
  until=time.monotonic()+90
  while not model.is_ready() and time.monotonic()<until:
   assert p.poll() is None
   time.sleep(.5)
  assert model.is_ready()
  startup=time.monotonic()-begin
  activate(owner,port,key,3072)
  cases=[
   ("discount.py","def discounted(price,percent):\n    return price-percent\n","Napraw obliczanie rabatu procentowego. Dla 100,20 ma być 80. Zachowaj nazwę funkcji.", "def discounted(price,percent):\n    return price * (1-percent/100)\n"),
   ("config.json",'{"quality":"low","fps":30,"audio":true}',"Zmień tylko wartość fps na 60. Zachowaj pozostałe pola.",'{"quality":"low","fps":60,"audio":true}'),
   ("inventory.py","def remaining(stock,rented):\n    return stock+rented\n","Napraw liczbę dostępnych sztuk: aktualny zapas minus wypożyczone sztuki. Zachowaj funkcję.","def remaining(stock,rented):\n    return stock-rented\n"),
   ("parse.py","def label(name):\n    return name.upper()\n","Zmień tylko funkcję tak, aby zwracała nazwę małymi literami.","def label(name):\n    return name.lower()\n")
  ]
  for path,original,task,expected in cases:
   q=time.monotonic()
   try:
    answer=model.edit_file(path,original,task,[])
    if path.endswith(".json"):ok=json.loads(answer)==json.loads(expected)
    else:
     # Compare exact AST, allow semantically equivalent discount expression
     # by checking approved algebraic alternatives only (never execute model output).
     a=ast.dump(ast.parse(answer),include_attributes=False);valid=[expected]
     if path=="discount.py":valid+=["def discounted(price,percent):\n    return price - price*percent/100\n","def discounted(price,percent):\n    return price*(100-percent)/100\n","def discounted(price,percent):\n    return price-price*(percent/100)\n"]
     ok=any(a==ast.dump(ast.parse(x),include_attributes=False) for x in valid)
    results.append({"case":path,"pass":ok,"elapsed_s":round(time.monotonic()-q,3),"answer":answer})
   except Exception as e:results.append({"case":path,"pass":False,"elapsed_s":round(time.monotonic()-q,3),"error":str(e)})
   print(results[-1],flush=True)
 finally:
  deactivate(owner);done.set();t.join();p.terminate()
  try:p.wait(5)
  except subprocess.TimeoutExpired:p.kill();p.wait(5)
 report={"sha256":h,"settings":{"context":3072,"batch":128,"ubatch":128,"threads":4},"startup_s":round(startup,3),"peak_process_RSS_GiB":round(peak[0]/1024**3,3),"results":results,"process_exited":p.poll() is not None}
 (root/".eval/qwen3b-code-proof067.json").write_text(json.dumps(report,indent=2))
 print(report)
