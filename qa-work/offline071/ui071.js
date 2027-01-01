/* Execute the real browser click handler against synthetic host UI/fetch.
   No browser/native UI claim; verify async ingress and draft/mode lifecycle. */
const fs=require("fs"),assert=require("assert");
const src=fs.readFileSync(process.argv[2],"utf8");
const a=src.indexOf('chatSend059.addEventListener("click",async()=>{');
const b=src.indexOf("\nfunction turn070Render",a);
assert(a>0&&b>a);const code=src.slice(a,b);
let click, busy=false, chatRevision059=0, current=[], stream, snapshots=0;
const chatField059={value:""},chatSend059={disabled:false,addEventListener:(ev,h)=>{assert.equal(ev,"click");click=h}};
const nodes={"turn-ceiling071":{value:"legacy",disabled:false},"turn070-choice":{replaceChildren(){}}, "turn-ceiling-status071":{textContent:""}};
const el=id=>nodes[id],chatLength059=()=>chatField059.value.length,status=x=>current.push(x),resetPreview=()=>{},chatSnapshot068=()=>true,chatRender=()=>{};
const navigator={locks:{request:async(_,__,fn)=>fn(true)}};
const chatStream=(message,ceiling)=>stream(message,ceiling);
const chatResult=async r=>{if(r.frame_draft)chatField059.value=r.frame_draft};
const api=async()=>{snapshots++;return {}};
eval(code);
(async()=>{
 let release;
 stream=(message,ceiling)=>new Promise(resolve=>{assert.equal(message,"Czym jest porcelana?");assert.equal(ceiling,"local_only");release=resolve});
 chatField059.value="Czym jest porcelana?";nodes["turn-ceiling071"].value="local_only";
 const pending=click();await Promise.resolve();assert(nodes["turn-ceiling071"].disabled);assert(chatSend059.disabled);
 release({network_ceiling071:"local_only"});await pending;
 assert.equal(nodes["turn-ceiling071"].value,"legacy");assert.equal(nodes["turn-ceiling-status071"].textContent,"Ta wiadomość: lokalnie.");assert(!nodes["turn-ceiling071"].disabled);
 stream=async()=>{throw Error("synthetic delivery error")};chatField059.value="Odczytaj plik";nodes["turn-ceiling071"].value="local_only";await click();
 assert.equal(chatField059.value,"Odczytaj plik");assert.equal(nodes["turn-ceiling071"].value,"local_only");assert(!chatSend059.disabled);assert.equal(snapshots,1);
 stream=async(m,c)=>({network_ceiling071:c,frame_draft:m});await click();assert.equal(nodes["turn-ceiling071"].value,"local_only");assert.equal(chatField059.value,"Odczytaj plik");
 stream=async(m,c)=>{assert.equal(c,"legacy");return {network_ceiling071:c}};nodes["turn-ceiling071"].value="legacy";await click();assert.equal(nodes["turn-ceiling-status071"].textContent,"Ta wiadomość: standardowo.");
 assert(src.includes("JSON.stringify({text,turn_epoch068:chatEpoch068,network_ceiling071})"));
 console.log("PASS actual composer listener async scope capture, disabled, accepted reset, failed retry retains mode, clarification retains draft, later standard explicit; synthetic DOM only");
})().catch(e=>{console.error(e);process.exit(1)});
