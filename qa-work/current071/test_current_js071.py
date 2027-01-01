"""Actual rendered source handlers, bounded fake DOM; not browser/native UI."""
import gui,subprocess,tempfile,pathlib
lines=gui.PAGE.splitlines()
starts=('let pilot070Token=','function pilot070State(','function pilot070Update(','function pilot070Forget(','el("pilot071-current").onchange=','el("pilot070-prepare").onclick=','el("pilot070-select").onclick=')
sel=[]
for st in starts:
 hit=[i for i,l in enumerate(lines) if l.startswith(st)]
 assert len(hit)==1,(st,hit)
 i=hit[0];sel.append(lines[i])
 if st.startswith('el("pilot071-current")'):
  while lines[i]!='};':i+=1;sel.append(lines[i])
pre=r'''
const assert=require("node:assert/strict");const elems=new Map();
const el=id=>{if(!elems.has(id))elems.set(id,{value:"",checked:false,hidden:false,disabled:false,textContent:""});return elems.get(id)};
let busy=false,chatField059={value:"Plakat.png ma dokładnie 400 x 220"},calls=[],run=[],error=false;
function status(s){}
function chatSnapshot068(r){return false}
function chatRender(h){}
async function api(name,data){calls.push([name,data]);if(name==="experience070_suggest")return {};if(error)throw Error("held");return {token:"signed",preview:"verified scope",history:[]}}
function pilot070Run(data){run.push(data)}
'''
post=r'''
(async()=>{
 el("pilot071-current").checked=true;el("pilot071-current").onchange();
 assert.equal(el("pilot071-legacy-goal").hidden,true);
 assert.equal(el("pilot070-rules").value,chatField059.value);
 assert.equal(calls.length,0);
 await el("pilot070-prepare").onclick();
 assert.deepEqual(calls[0],["pilot070_read_prepare_current",{criteria_body:chatField059.value}]);
 assert.equal(el("pilot071-current").disabled,true);assert.equal(run.length,0);
 el("pilot070-rules").value="changed";el("pilot070-select").onclick();assert.equal(run.length,0);
 el("pilot070-rules").value=chatField059.value;el("pilot070-select").onclick();
 assert.deepEqual(run,[{op:"select",token:"signed",confirmation:true}]);
 pilot070Forget();
 el("pilot071-current").checked=false;el("pilot071-current").onchange();
 assert.equal(el("pilot071-legacy-goal").hidden,false);
 el("pilot070-goal").value="old goal";el("pilot070-rules").value="old rules";
 await el("pilot070-prepare").onclick();
 assert.deepEqual(calls.at(-2),["pilot070_read_prepare",{read_goal:"old goal",criteria_goal:"old rules"}]);
 pilot070Forget();el("pilot071-current").checked=true;el("pilot071-current").onchange();
 assert.equal(el("pilot070-rules").value,"old rules"); // existing draft untouched
 error=true;await el("pilot070-prepare").onclick();assert.equal(pilot070Token,null);assert.equal(el("pilot071-current").disabled,false);
 console.log("PASS actual criterion-only/legacy UI handlers, retained draft, no auto read and stale edited criteria hold (fake DOM, no browser claim)");
})().catch(e=>{console.error(e);process.exit(1)});
'''
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td)/'test.js';p.write_text(pre+'\n'.join(sel)+post,encoding='utf-8');subprocess.run(['node',str(p)],check=True)
