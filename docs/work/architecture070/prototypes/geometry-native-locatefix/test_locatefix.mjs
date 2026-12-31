import fs from 'node:fs';import crypto from 'node:crypto';import {Worker} from 'node:worker_threads';import {spawnSync} from 'node:child_process';
const p=new URL('./',import.meta.url),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const original=fs.readFileSync(new URL('../geometry-native-diagnostic/generated/geometry-worker.mjs',p),'utf8');
const fixed=fs.readFileSync(new URL('./generated/geometry-worker.mjs',p),'utf8');
if(sha(Buffer.from(original))!=='ead2ce2bddba0f13d12456bdf5cfb8e20811603401d941d6110c8740d45920ac'||sha(Buffer.from(fixed))!=='8a9ae91eac9b463f00f0250b7af13c46ee9e91565e9b93ab018182a9d5086ddb')throw Error('pin');
const target='new URL("manifold.wasm",import.meta.url).href';
for(const w of [original,fixed])if(w.split(target).length!==2)throw Error('unexpected Emscripten source');
const b=URL.createObjectURL(new Blob(['x']));let why='';try{new URL('manifold.wasm',b)}catch(e){why=e.name}finally{URL.revokeObjectURL(b)}
if(why!=='TypeError')throw Error('opaque URL expectation');
const opaque=w=>w.replace(target,'new URL("manifold.wasm","blob:https://bob-geometry.invalid/01234567").href');
const adapter=new URL('./test_adapter.mjs',p),id='0123456789abcdef0123456789abcdef';
async function run(text,source,requestSha=sha(source)){
 const url=new URL('./generated/scratch-worker.mjs',p);fs.writeFileSync(url,text);
 const w=new Worker(adapter,{workerData:{workerUrl:url.href}}),events=[];
 try{return await new Promise((resolve,reject)=>{
  const timer=setTimeout(()=>reject(Error("timeout")),8000);
  w.on("error",e=>{clearTimeout(timer);reject(e)});
  w.on("message",m=>{
   if(m.kind==='ready'){w.postMessage({kind:"run",id,source:source.toString('utf8'),sourceSha:requestSha});return}
   if(m.kind==='diag'){events.push(m.code);return}
   clearTimeout(timer);resolve({kind:m.kind,events,sha:m.sha256,bytes:m.data?Buffer.from(m.data):null});
  });
 })}finally{await w.terminate();fs.unlinkSync(url)}
}
const fixture=name=>fs.readFileSync(new URL('../geometry-native/'+name+'.json',p));
let a=await run(opaque(original),fixture('ring-before'));
if(a.kind!=='held'||!a.events.includes('worker_fail_wasm_init_TypeError'))throw Error('no matching failure');
console.log('Original actual Node WASM worker opaque URL emulation held exact stage',a.events.join(','));
const names=['ring-before','ring-after','cup-before','cup-after','joined-before','joined-after'];
for(const name of names){
 const source=fixture(name);
 const expected=spawnSync('node',[new URL('../geometry/geometry.mjs',p).pathname,'--binary'],{input:source,maxBuffer:600000,timeout:12000});
 if(expected.status!==0)throw Error('golden failed');
 for(const [mode,w] of [['normal',fixed],['opaque',opaque(fixed)]]){
  const q=await run(w,source);if(q.kind!=='result'||!q.bytes.equals(expected.stdout)||q.sha!==sha(expected.stdout))throw Error('parity '+name+' '+mode);
  console.log('EXACT',mode,name,q.sha);
 }
}
let src=fixture('cup-after'),bad=await run(opaque(fixed),src,'0'.repeat(64));
if(bad.kind!=='held'||!bad.events.includes('worker_fail_source_hash_Error'))throw Error('source guard');
let spec=JSON.parse(src);spec.shape={op:'arbitrary'};bad=await run(opaque(fixed),Buffer.from(JSON.stringify(spec)));
if(bad.kind!=='held'||!bad.events.includes('worker_fail_schema_Error'))throw Error('schema guard');
const marker='return locateFile("manifold.wasm")';if(fixed.split(marker).length!==2)throw Error('locateFile marker');
bad=await run(opaque(fixed.replace(marker,'return locateFile("unexpected.bin")')),src);
if(bad.kind!=='held'||!bad.events.includes('worker_fail_wasm_init_Error'))throw Error('unexpected logical name');
console.log('HELD source digest/unknown operation/unexpected logical filename; fetch and XHR denied by adapter. Not Android or native browser.');
