"""Execute the exact GUI scheduler in Node with deterministic virtual clock."""
import subprocess,shutil,unittest
from pathlib import Path
class PollVisibility066(unittest.TestCase):
 @unittest.skipUnless(shutil.which("node"),"Node required for exact JavaScript test")
 def test_background_resume_and_inflight(self):
  s=(Path(__file__).resolve().parents[1]/"gui.py").read_text()
  scheduler=s.split("let remotePollTimer066=null;",1)[1].split('api("chat_history").then',1)[0]
  script=r'''
const assert=require("node:assert/strict");let now=0,id=0,calls=0,saves=0,busy=false,ghConnected=true,resolve=null;
const pending=new Map();const document={hidden:false,listener:null,addEventListener(name,fn){assert.equal(name,"visibilitychange");this.listener=fn}};
function setTimeout(fn,delay){pending.set(++id,{fn,at:now+delay});return id}
function clearTimeout(id){pending.delete(id)}
async function api(action){assert.equal(action,"chat_poll");calls++;return await new Promise(r=>resolve=r)}
async function chatResult(r){assert.equal(r,"same approved run");saves++}
function status(s){throw new Error(s)}
function visibility(hidden){document.hidden=hidden;document.listener()}
function advance(ms){now+=ms;for(const [id,p] of [...pending])if(p.at<=now){pending.delete(id);p.fn()}}
async function flush(){for(let i=0;i<8;i++)await Promise.resolve()}
'''
  script+="let remotePollTimer066=null;"+scheduler
  script+=r'''
(async()=>{
 assert.equal(pending.size,1);visibility(true);assert.equal(pending.size,0);
 advance(120000);assert.equal(calls,0);
 visibility(false);advance(0);assert.equal(calls,1);assert.equal(busy,true);
 visibility(true);resolve("same approved run");await flush();assert.equal(saves,1);assert.equal(pending.size,0);
 advance(90000);assert.equal(calls,1);
 visibility(false);advance(0);assert.equal(calls,2);
 visibility(true);visibility(false);advance(0);assert.equal(calls,2);assert.equal(pending.size,1);
 resolve("same approved run");await flush();assert.equal(saves,2);assert.equal(pending.size,1);
 advance(29999);assert.equal(calls,2);advance(1);assert.equal(calls,3);
 resolve("same approved run");await flush();assert.equal(saves,3);assert.equal(pending.size,1);
 console.log("PASS no hidden timers; in-flight result saved; exact one resumed read; no duplicate timer after visibility race");
})().catch(e=>{console.error(e);process.exit(1)});
'''
  result=subprocess.run([shutil.which("node"),"-"],input=script,text=True,capture_output=True,timeout=10)
  self.assertEqual(result.returncode,0,result.stderr+result.stdout)
  print(result.stdout.strip())
if __name__=="__main__":unittest.main()
