"""Regression for the retained Windows 0.65 automatic poll.

Windows visibility enhancement WITHHELD: native hidden state could not be
verified. This test proves only legacy coordination, not background pausing.
The Android implementation is verified independently.
"""
import subprocess,shutil,unittest
from pathlib import Path
class RetainedWindowsPoll066(unittest.TestCase):
 @unittest.skipUnless(shutil.which("node"),"Node required for exact JavaScript test")
 def test_legacy_busy_guard_and_recovery(self):
  s=(Path(__file__).resolve().parents[1]/"gui.py").read_text()
  expected='window.setInterval(async()=>{if(busy||!ghConnected)return;busy=true;try{await chatResult(await api("chat_poll"))}catch(e){status(e.message)}finally{busy=false}},30000);'
  self.assertEqual(s.count(expected),1,"Exact earlier 30s poll behavior retained")
  self.assertNotIn("scheduleRemotePoll066",s)
  script=r'''
const assert=require("node:assert/strict");let tick,calls=0,saves=0,busy=false,ghConnected=false,resolve,reject,errors=[];
const window={setInterval(fn,ms){assert.equal(ms,30000);assert.equal(tick,undefined);tick=fn}};
function api(action){assert.equal(action,"chat_poll");calls++;return new Promise((ok,fail)=>{resolve=ok;reject=fail})}
async function chatResult(r){assert.equal(r,"same approved run");saves++}
function status(s){errors.push(s)}
'''
  script+=expected
  script+=r'''
(async()=>{
 await tick();assert.equal(calls,0);
 ghConnected=true;busy=true;await tick();assert.equal(calls,0);busy=false;
 let first=tick();assert.equal(calls,1);assert.equal(busy,true);
 await tick();assert.equal(calls,1);
 reject(new Error("network unavailable"));await first;
 assert.equal(busy,false);assert.deepEqual(errors,["network unavailable"]);
 let next=tick();assert.equal(calls,2);resolve("same approved run");await next;
 assert.equal(saves,1);assert.equal(busy,false);
 console.log("PASS retained legacy Windows poll cadence, busy/connection guard and network recovery; visibility enhancement WITHHELD");
})().catch(e=>{console.error(e);process.exit(1)});
'''
  result=subprocess.run([shutil.which("node"),"-"],input=script,text=True,capture_output=True,timeout=10)
  self.assertEqual(result.returncode,0,result.stderr+result.stdout)
  print(result.stdout.strip())
if __name__=="__main__":unittest.main()
