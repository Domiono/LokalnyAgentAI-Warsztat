import fs from 'node:fs';import crypto from 'node:crypto';import {Worker} from 'node:worker_threads';import {spawnSync} from 'node:child_process';import {performance} from 'node:perf_hooks';
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const fixtures=new URL('../geometry-revision/scratch/',import.meta.url);
const workerUrl=new URL('./scratch/geometry-worker.mjs',import.meta.url);
const workerManifest=JSON.parse(fs.readFileSync(new URL('./scratch/worker-manifest.json',import.meta.url)));
if(sha(fs.readFileSync(workerUrl))!==workerManifest.worker_sha256)throw Error('worker digest mismatch');
function create(){return new Worker(new URL('./node_adapter.mjs',import.meta.url),{workerData:{workerUrl:workerUrl.href}})}
async function run(source,requestSha=sha(source),cancel=false){
 const w=create();const start=performance.now();let started=false;
 try{return await new Promise((resolve,reject)=>{
  const timer=setTimeout(()=>reject(Error("timeout")),8000);
  w.on("error",e=>{clearTimeout(timer);reject(e)});
  w.on("message",async m=>{
   if(m.kind==="ready"){started=true;w.postMessage({kind:"run",id:"0123456789abcdef0123456789abcdef",source:source.toString('utf8'),sourceSha:requestSha});
    if(cancel){await w.terminate();clearTimeout(timer);resolve({kind:'cancelled',ms:performance.now()-start});}
    return;
   }
   if(cancel)return;
   clearTimeout(timer);
   if(m.kind==='result'){if(m.id!=="0123456789abcdef0123456789abcdef"||sha(Buffer.from(m.data))!==m.sha256)reject(Error("receipt SHA"));else resolve({kind:m.kind,data:Buffer.from(m.data),ms:performance.now()-start})}
   else resolve({kind:m.kind,ms:performance.now()-start});
  });
 })}finally{await w.terminate();}
}
for(const name of ['ring','cup','joined'])for(const phase of ['before','after']){
 const source=fs.readFileSync(new URL(name+'-'+phase+'.json',fixtures));
 const expected=spawnSync('node',[new URL('../geometry/geometry.mjs',import.meta.url).pathname,'--binary'],{input:source,maxBuffer:600000,timeout:12000});
 if(expected.status!==0)throw Error(expected.stderr.toString());
 const actual=await run(source);if(actual.kind!=='result'||!actual.data.equals(expected.stdout))throw Error(name+' '+phase+' parity');
 console.log('WORKER_BINARY_EXACT',name,phase,'bytes',actual.data.length,'sha',sha(actual.data),'ms',Math.round(actual.ms));
}
const source=fs.readFileSync(new URL('cup-after.json',fixtures));if((await run(source,'0'.repeat(64))).kind!=='held')throw Error('tampered source accepted');
const bad=JSON.parse(source);bad.shape={op:'arbitrary'};if((await run(Buffer.from(JSON.stringify(bad)))).kind!=='held')throw Error('unsupported plan accepted');
const cancelled=await run(source,sha(source),true);if(cancelled.kind!=='cancelled')throw Error('cancel');if((await run(source)).kind!=='result')throw Error('recovery');
console.log('HELD source digest/unknown operation; actual worker cancelled and recovered',Math.round(cancelled.ms),'ms; Node process peak RSS KiB',process.resourceUsage().maxRSS);
