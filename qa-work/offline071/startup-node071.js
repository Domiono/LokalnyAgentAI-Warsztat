/* Actual extracted page startup + click handler, real authenticated loopback HTTP. Synthetic DOM only. */
const fs=require('fs'),assert=require('assert');
const [source,base,token,mode]=process.argv.slice(2);const src=fs.readFileSync(source,'utf8');
const a=src.indexOf('window.setInterval(async()=>{if(busy||!ghConnected)return;busy=true;try{await chatResult(await api("chat_poll"))}');
const b=src.indexOf('\nlet suggestion=null;',a);assert(a>0&&b>a);const code=src.slice(a,b);
let busy=false,ghConnected=false,pending=[],statusText='',timers=[];const nodes={ghstartup:{},'workshop-status':{textContent:''}};
const el=id=>nodes[id];const window={setInterval:(cb,m)=>timers.push([cb,m])};const chatSnapshot068=()=>true,chatRender=()=>{},autoLabel=()=>{},chatResult=()=>{},connected=()=>{ghConnected=true},status=s=>statusText=s;
function api(name,data={}){const p=fetch(base+'/api/'+name,{method:'POST',headers:{'X-Agent-Token':token,'Content-Type':'application/json'},body:JSON.stringify(data)}).then(async r=>({code:r.status,body:await r.json()}));pending.push(p);return p.then(r=>{if(r.code!==200)throw Error(r.body.error||'status '+r.code);return r.body});}
(async()=>{
 eval(code);await Promise.all(pending);await Promise.resolve();
 if(mode==='old'){console.log('old automatic startup was invoked');return;}
 assert.equal(typeof nodes.ghstartup.onclick,'function');assert.equal(timers.length,1);await timers[0][0]();assert(!ghConnected);
 const turn=await api('chat_send',{text:'Czym jest porcelana?',network_ceiling071:'local_only'});assert.equal(turn.network_ceiling071,'local_only');
 // Backend must not accept legacy/status request without an explicit confirmation field.
 const bad=await fetch(base+'/api/gh_startup',{method:'POST',headers:{'X-Agent-Token':token,'Content-Type':'application/json'},body:'{}'});assert.equal(bad.status,400);
 console.log('before-explicit');
 // Do not call explicit yet: prove zero attempts independently using first child run.
 if(mode==='explicit'){await nodes.ghstartup.onclick();assert(nodes['workshop-status'].textContent.includes('Nie potwierdzono połączenia'));console.log('explicit clicked');}
})().catch(e=>{console.error(e);process.exit(1)});
