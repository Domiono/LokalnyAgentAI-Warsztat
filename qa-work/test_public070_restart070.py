"""Actual process restart of Bob's public pilot using only synthetic localhost sources and ephemeral host key.
Native DPAPI is tested separately; this is not live internet or native key proof.
"""
import json,os,subprocess,sys,tempfile,urllib.request,urllib.error
from pathlib import Path
from test_public070_windows_browser import CHILD,stop
marker="gui.serve(gui.State(Workspace(root),Memory(str(db)),NoModel()),no_browser=True)"
assert CHILD.count(marker)==1
CHILD=CHILD.replace(marker,"state=gui.State(Workspace(root),Memory(str(db)),NoModel());key=sys.stdin.buffer.read(32);assert len(key)==32;state._public070_host_key_provider=lambda explicit,retained:key;gui.serve(state,no_browser=True)")
DATA={"url_a":"https://a.example.org/doc","url_b":"https://b.example.org/doc","topic":"masy Lira bez akumulatora","phrase":"Obudowa Lira jest aluminiowa.","measure_before":"Masa Lira bez akumulatora wynosi","measure_unit":"kg","measure_after":"w obudowie."}
def server(root,db,trace,key):
 p=subprocess.Popen([sys.executable,"-u","-c",CHILD,str(root),str(db),str(trace)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 p.stdin.write(key);p.stdin.flush();p.stdin.close();url=p.stdout.readline().decode().strip().split()[-1];assert url.startswith("http://127.0.0.1:");return p,url
def api(url,name,data,expected=200):
 base,token=url.split("#");rq=urllib.request.Request(base+"api/"+name,json.dumps(data).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token})
 try:
  with urllib.request.urlopen(rq,timeout=20) as r:b=r.read();assert r.status==expected,(name,r.status,expected)
 except urllib.error.HTTPError as e:assert e.code==expected,(name,e.code,expected);return json.loads(e.read())
 if name.endswith("_stream"):return [json.loads(l) for l in b.splitlines() if l]
 return json.loads(b)
def run(url,op,t):
 rows=api(url,"pilot070_public_stream",{"op":op,"token":t,"confirmation":True});assert not any("error" in x for x in rows),rows;return next(x["result"] for x in rows if "result" in x)
def proof(result):return {"confirmation":True,**{k:result["anchor"][k] for k in ("goal_sha","session","receipt_id")}}
def main():
 with tempfile.TemporaryDirectory() as d:
  td=Path(d);root=td/"project";root.mkdir();(root/"original.txt").write_bytes(b"untouched");db=td/"chat.sqlite";trace=td/"trace.txt";key=os.urandom(32)
  p,url=server(root,db,trace,key)
  try:
   api(url,"pilot070_public_enable",{"confirmation":True});r=api(url,"pilot070_public_prepare",DATA);assert not trace.exists()
   partial=run(url,"start",r["token"]);assert partial["status"]=="paused" and trace.read_text().splitlines()==["a.example.org /doc","b.example.org /doc"]
  finally:stop(p)
  p,url=server(root,db,trace,key)
  try:
   restored=api(url,"pilot070_public_recover",{"confirmation":True});assert proof(restored)==proof(partial) and restored["source_cards"]==partial["source_cards"];assert len(trace.read_text().splitlines())==2
   r=api(url,"pilot070_public_retry_prepare",{"confirmation":True});assert r["urls"]==[DATA["url_b"]];result=run(url,"retry",r["token"]);assert len(trace.read_text().splitlines())==3 and "sprzeczne deklaracje" in result["answer"]
   q=api(url,"pilot070_public_prepare",DATA);api(url,"pilot070_public_discard",{"confirmation":True,"token":q["token"]});assert proof(api(url,"pilot070_public_recover",{"confirmation":True}))==proof(result)
   bad=api(url,"pilot070_public_stream",{"op":"start","token":q["token"],"confirmation":True});assert any("error" in e for e in bad)
   before=api(url,"chat_history",{})["history"];api(url,"pilot070_public_publish",proof(partial),400);api(url,"pilot070_public_discard",proof(partial),400);assert api(url,"chat_history",{})["history"]==before
   published=api(url,"pilot070_public_publish",proof(result));assert "sprzeczne deklaracje" in published["answer"];after=api(url,"chat_history",{})["history"]
   api(url,"pilot070_public_publish",proof(result),400);assert api(url,"chat_history",{})["history"]==after
   assert trace.read_text().splitlines()==["a.example.org /doc","b.example.org /doc","b.example.org /doc"]
  finally:stop(p)
  p,url=server(root,db,trace,key)
  try:
   assert api(url,"chat_history",{})["history"]==after
   assert not api(url,"pilot070_public_status",{})["retained"]
   api(url,"pilot070_public_publish",proof(result),400);assert api(url,"chat_history",{})["history"]==after
   assert (root/"original.txt").read_bytes()==b"untouched" and len(trace.read_text().splitlines())==3
  finally:stop(p)
 print("PASS actual public process restart with synthetic host key: identical authenticated partial receipt, missing-only GET, canceled review retained capture, stale proof held, exact publication once and restart no replay.")
if __name__=="__main__":main()
