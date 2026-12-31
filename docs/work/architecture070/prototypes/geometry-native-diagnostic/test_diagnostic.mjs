import fs from 'node:fs';import crypto from 'node:crypto';import {Worker} from 'node:worker_threads';import {spawnSync} from 'node:child_process';
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const url=new URL('./generated/geometry-worker.mjs',import.meta.url),adapter=new URL('../geometry-mobile/node_adapter.mjs',import.meta.url);
const fixture=new URL('../geometry-native/',import.meta.url),id='0123456789abcdef0123456789abcdef';
async function run(source,requestSha=sha(source)){
 const w=new Worker(adapter,{workerData:{workerUrl:url.href}}),events=[];
 try{return await new Promise((resolve,reject)=>{
  const timer=setTimeout(()=>reject(Error("timeout")),8000);
  w.on("error",e=>{clearTimeout(timer);reject(e)});
  w.on("message",m=>{
   if(m.kind==="ready"){w.postMessage({kind:"run",id,source:source.toString('utf8'),sourceSha:requestSha});return}
   if(m.kind==="diag"){if(m.id!==id||!/^([a-zA-Z0-9_]{1,90})$/.test(m.code))return reject(Error("telemetry scope"));events.push(m.code);return}
   clearTimeout(timer);
   if(m.kind==='result'){if(m.id!==id||sha(Buffer.from(m.data))!==m.sha256)reject(Error("receipt SHA"));else resolve({kind:m.kind,data:Buffer.from(m.data),events})}
   else resolve({kind:m.kind,events});
  });
 })}finally{await w.terminate()}
}
for(const name of ['ring','cup','joined'])for(const phase of ['before','after']){
 const source=fs.readFileSync(new URL(name+'-'+phase+'.json',fixture));
 const expected=spawnSync('node',[new URL('../geometry/geometry.mjs',import.meta.url).pathname,'--binary'],{input:source,maxBuffer:600000,timeout:12000});
 const actual=await run(source);
 if(expected.status!==0||actual.kind!=='result'||!actual.data.equals(expected.stdout)||actual.events.join(',')!=='worker_scope_ok,source_hash_ok,wasm_init,wasm_ready,receipt_ready')throw Error(name+' '+phase+' parity');
 console.log('EXACT',name,phase,sha(actual.data),actual.events.join(','));
}
const source=fs.readFileSync(new URL('cup-after.json',fixture));let bad=await run(source,'0'.repeat(64));
if(bad.kind!=='held'||!bad.events.includes('worker_fail_source_hash_Error'))throw Error('wrong digest diagnostic');
let spec=JSON.parse(source);spec.shape={op:'arbitrary'};bad=await run(Buffer.from(JSON.stringify(spec)));
if(bad.kind!=='held'||!bad.events.includes('worker_fail_schema_Error'))throw Error('unknown op diagnostic');
console.log('HELD source digest/unknown operation precise safe stage codes');
