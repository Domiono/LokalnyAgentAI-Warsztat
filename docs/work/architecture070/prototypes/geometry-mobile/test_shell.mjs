import fs from 'node:fs';import vm from 'node:vm';import crypto from 'node:crypto';import {Worker as NodeWorker} from 'node:worker_threads';import {spawnSync} from 'node:child_process';
const CHUNK=32768,sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const shell=fs.readFileSync(new URL('./private_shell070.js',import.meta.url),'utf8');
const workerUrl=new URL('./scratch/geometry-worker.mjs',import.meta.url),workerBytes=fs.readFileSync(workerUrl),workerSha=sha(workerBytes);
const fixture=fs.readFileSync(new URL('../geometry-revision/scratch/cup-after.json',import.meta.url)),encoded=workerBytes.toString('base64');
const id='0123456789abcdef0123456789abcdef';
async function simulate(mode){
 const blobMap=new Map();let listener,workers=0,workerStarted=false,closed=false,hostSeq=0,out=[],startInfo,port,resolve,reject,deadline;
 const p=new Promise((a,b)=>{resolve=a;reject=b;deadline=setTimeout(()=>reject(Error("shell timeout")),10000)});
 class ActualWorkerAdapter{
  constructor(blobURL,options){this.dead=false;this.q=[];this.onmessage=null;this.onerror=null;
   if(options.type!=='module')throw Error('not module');
   const blob=blobMap.get(blobURL);if(!blob)throw Error('missing blob');
   blob.arrayBuffer().then(b=>{
    if(!Buffer.from(b).equals(workerBytes))throw Error('blob bytes not exact');
    if(this.dead)return;
    const w=new NodeWorker(new URL('./node_adapter.mjs',import.meta.url),{workerData:{workerUrl:workerUrl.href}});this.w=w;workers++;
    w.on('error',e=>this.onerror?.(e));w.on('message',d=>{
     if(d.kind==='ready'){workerStarted=true;this.ready=true;for(const x of this.q)w.postMessage(x);this.q=[]}
     else this.onmessage?.({data:d});
    });
   }).catch(e=>this.onerror?.(e));
  }
  postMessage(x){if(this.dead)return;if(this.ready)this.w.postMessage(x);else this.q.push(x)}
  terminate(){this.dead=true;this.w?.terminate()}
 }
 function deliver(d){queueMicrotask(()=>{if(!closed)port.onmessage({data:JSON.stringify({...d,id})})})}
 function hostMessage(raw){
  const m=JSON.parse(raw);if(m.id!==id){reject(Error("ID changed"));return}
  if(m.kind==='ready'){
   if(mode==='order'){deliver({kind:'worker_chunk',seq:1,data:encoded.slice(0,CHUNK)});return}
   deliver({kind:'worker_chunk',seq:0,data:encoded.slice(0,CHUNK)});
  }else if(m.kind==='ack'){
   if(m.seq!==hostSeq){reject(Error('ack order'));return}hostSeq++;
   if(mode==='cancel'&&hostSeq===2){deliver({kind:'cancel'});return}
   let start=hostSeq*CHUNK;if(start>=encoded.length)deliver({kind:'worker_finish',count:hostSeq});
   else deliver({kind:'worker_chunk',seq:hostSeq,data:encoded.slice(start,start+CHUNK)})
  }else if(m.kind==='result_start'){startInfo=m}
  else if(m.kind==='result_chunk'){
   if(!startInfo||m.seq!==out.length||m.data.length>CHUNK){reject(Error('result order'));return}
   out.push(m.data);deliver({kind:'result_ack',seq:m.seq})
  }else if(m.kind==='done'){
   const data=Buffer.from(out.join(''),'base64');
   if(out.length!==startInfo.count||data.length!==m.size||sha(data)!==m.sha||m.sha!==startInfo.sha){reject(Error('receipt'));return}
   resolve({kind:'result',data,workerStarted,workers,hostSeq});
  }else if(m.kind==='held')resolve({kind:'held',workers,workerStarted});else reject(Error('unexpected'));
 }
 port={postMessage:hostMessage,start(){},close(){closed=true;if(mode==='cancel')resolve({kind:'cancelled',workerStarted,workers,hostSeq})},onmessage:null};
 const context=vm.createContext({window:{addEventListener:(kind,fn)=>{if(kind==='message')listener=fn}},crypto:crypto.webcrypto,
  TextEncoder,TextDecoder,Uint8Array,ArrayBuffer,Blob,Worker:ActualWorkerAdapter,URL:{createObjectURL:blob=>{let key='blob:fixture';blobMap.set(key,blob);return key},revokeObjectURL:k=>blobMap.delete(k)},
  atob,btoa,setTimeout,clearTimeout});
 vm.runInContext(shell,context);
 listener({data:JSON.stringify({kind:'init',id,workerSha:mode==='tamper'?'0'.repeat(64):workerSha,workerBytes:workerBytes.length,source:fixture.toString('utf8'),sourceSha:sha(fixture)}),ports:[port]});
 try{return await p}finally{clearTimeout(deadline)}
}
const original=spawnSync('node',[new URL('../geometry/geometry.mjs',import.meta.url).pathname,'--binary'],{input:fixture,maxBuffer:600000,timeout:12000});
if(original.status!==0)throw Error('baseline');
const ok=await simulate('valid');if(ok.kind!=='result'||!ok.data.equals(original.stdout)||!ok.workerStarted||ok.workers!==1||ok.hostSeq!==Math.ceil(encoded.length/CHUNK))throw Error('shell parity');
console.log('SHELL transport simulated; actual worker exact receipt',ok.data.length,'sha',sha(ok.data),'acknowledged chunks',ok.hostSeq);
for(const mode of ['tamper','order','cancel']){const r=await simulate(mode);if(r.kind!==(mode==='cancel'?'cancelled':'held')||r.workers)throw Error(mode+' accepted');console.log('SHELL HELD',mode,'no worker started')}
const recovered=await simulate('valid');if(!recovered.data.equals(original.stdout))throw Error('recovery');
console.log('SHELL recovery exact; Node VM port emulation, not real WebView/CSP proof');
