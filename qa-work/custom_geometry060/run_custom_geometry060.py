"""One real model experiment. No production mode restrictions are removed.

Run on a disposable Linux CI machine, never on a user's device. Capture
actual returned geometry, rendered sketches, failures and peak server RAM.
"""
import json, os, sys, time, subprocess, threading, urllib.request, re
from pathlib import Path
from custom_recipe060 import parse_rel, REL_PROMPT
from sketch_renderer059 import render, _rotation, _bound

OUT=Path("result-custom060");OUT.mkdir(exist_ok=True)
LIMIT= (4.5*1024**3)
CASES=[
 ("headphone_stand","Zrób prosty stojak na słuchawki, około 18 × 18 × 30 cm, z okrągłą podstawą, pionowym metalowym słupkiem i drewnianą poprzeczką na górze.",(.18,.18,.30),3),
 ("birdhouse","Zrób mały drewniany domek dla ptaków o wymiarach około 24 × 24 × 32 cm, podłoga, ściany, dach dwuspadowy. Użyj prostych brył, przekręć elementy dachu.",(.24,.24,.32),5),
 ("desk_lamp","Zrób prostą lampkę biurkową o wymiarach około 20 × 20 × 35 cm: okrągła podstawa, pionowa noga i stożkowy klosz na górze. Metal i matowa powierzchnia.",(.20,.20,.35),3),
]
def http(path,data=None,timeout=10):
 req=urllib.request.Request("http://127.0.0.1:18191"+path,data=json.dumps(data).encode() if data is not None else None,headers={"Content-Type":"application/json"})
 # Force local loopback instead of an environment proxy.
 with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=timeout) as response:
  return json.load(response)
def bounds(recipe):
 boxes=[]
 for p in recipe["parts"]:
  r=_rotation(p["rotation"]);half=[x/2 for x in p["size"]]
  ext=[_bound(p,r,half,tuple(1.0 if a==axis else 0.0 for a in range(3))) for axis in range(3)]
  boxes.append([(p["position"][a]-ext[a],p["position"][a]+ext[a]) for a in range(3)])
 lo=[min(b[a][0] for b in boxes) for a in range(3)]
 hi=[max(b[a][1] for b in boxes) for a in range(3)]
 # Loose AABB contact screening, not actual mesh intersection proof.
 seen={0};queue=[0]
 while queue:
  i=queue.pop()
  for j,b in enumerate(boxes):
   if j not in seen and all(min(x[1],y[1])-max(x[0],y[0])>=-.015 for x,y in zip(boxes[i],b)):
    seen.add(j);queue.append(j)
 return [round(hi[a]-lo[a],5) for a in range(3)],round(lo[2],5),len(seen)==len(boxes)
engine,model=map(str,map(Path,sys.argv[1:3]))
env={k:v for k,v in os.environ.items() if not any(w in k.upper() for w in ("TOKEN","PASSWORD","SECRET","API_KEY"))}
command=[engine,"-m",model,"--host","127.0.0.1","--port","18191","-c","2048","-t","2","--batch-size","64","--parallel","1","--jinja","--no-ui","-ngl","0"]
peak=0;limit_hit=False;results=[]
with (OUT/"server.log").open("w") as log:
 server=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,env=env)
 def monitor():
  global peak,limit_hit
  while server.poll() is None:
   try:
    status=Path(f"/proc/{server.pid}/status").read_text()
    m=re.search(r"^VmHWM:\s+(\d+) kB",status,re.M)
    if m:peak=max(peak,1024*int(m[1]))
    if peak>LIMIT:
     limit_hit=True;server.terminate();break
   except OSError:pass
   time.sleep(.25)
 monitor_thread=threading.Thread(target=monitor,daemon=True);monitor_thread.start()
 try:
  deadline=time.monotonic()+120
  while True:
   if server.poll() is not None or time.monotonic()>deadline:raise RuntimeError("Engine start failed")
   try:
    if http("/health").get("status")=="ok":break
   except (OSError,ValueError):pass
   time.sleep(2)
  for key,task,wanted,min_parts in CASES:
   t=time.monotonic();record={"case":key,"target_m":wanted,"min_parts":min_parts}
   try:
    resp=http("/v1/chat/completions",{"model":"local","messages":[{"role":"system","content":REL_PROMPT},{"role":"user","content":task}],"temperature":.05,"seed":41,"max_tokens":600},timeout=300)
    content=resp["choices"][0]["message"]["content"]
    record.update({"usage":resp.get("usage"),"finish_reason":resp["choices"][0].get("finish_reason")})
    (OUT/f"{key}-raw.txt").write_text(content,encoding="utf-8")
    recipe=parse_rel(content);(OUT/f"{key}.json").write_text(json.dumps(recipe,indent=2),encoding="utf-8")
    dims,ground,connected=bounds(recipe)
    record.update({"valid":True,"parts":len(recipe["parts"]),"dimensions_m":dims,"ground_z":ground,
      "aabb_connected":connected,"name":recipe["name"],"part_names":[p["name"] for p in recipe["parts"]]})
    for view in ("studio","front","right"):
     (OUT/f"{key}-{view}.png").write_bytes(render(recipe,view))
    record["geometry_screen"]=connected and abs(ground)<=.025 and len(recipe["parts"])>=min_parts and all(.65*t<=a<=1.35*t for a,t in zip(dims,wanted))
   except (KeyError,ValueError,OSError,RuntimeError,TypeError) as e:
    record.update({"valid":False,"geometry_screen":False,"error":type(e).__name__+": "+str(e)[:200]})
   record["seconds"]=round(time.monotonic()-t,2);results.append(record);print(json.dumps(record),flush=True)
   if limit_hit or server.poll() is not None:break
 finally:
  if server.poll() is None:server.terminate()
  try:server.wait(timeout=10)
  except subprocess.TimeoutExpired:server.kill();server.wait()
  monitor_thread.join(timeout=3)
  report={"model":"Qwen2.5-Coder-3B-Instruct Q4_K_M pinned, relation-based deterministic placement experiment","context":2048,"threads":2,"peak_rss_bytes":peak,"ceiling_hit":limit_hit,"cases":results,"note":"Experimental Linux CPU only. Geometry screen is not semantic/visual validation or phone proof."}
  (OUT/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print("BENCHMARK FINISHED; inspect actual model results, not a feature pass",flush=True)
