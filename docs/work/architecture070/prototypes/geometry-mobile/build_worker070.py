"""Build self-contained trusted WASM module worker from exactly pinned local package and CSG engine."""
import pathlib,hashlib,base64,json
P=pathlib.Path(__file__).parent;G=P.parent/'geometry';out=P/'scratch';out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={'manifold.js':'9219875177004a22843907ab8614dcc90f92e615f875a3d92d4ee928c0d6a56d','manifold.wasm':'9d749c9e04e6c2af502f2748b4f2fc667e10ecb10ed04ecd63148d8a8f001695','geometry.mjs':'f525bd0c345aa9346268e32586afb85cea4b283594e64883bf4ed634ee21f80a'}
js=(G/'package/manifold.js').read_bytes();wasm=(G/'package/manifold.wasm').read_bytes();engine=(G/'geometry.mjs').read_bytes()
assert sha(js)==pins['manifold.js'] and sha(wasm)==pins['manifold.wasm'] and sha(engine)==pins['geometry.mjs']
js=js.decode();assert js.count('export default Module;')==1
engine=engine.decode()
common=engine[engine.index('const fail='):engine.index('const js=')]
validation=engine[engine.index('let spec=JSON.parse(source);'):engine.index(' const receipt=')]
assert 'process.' not in validation and 'fs.' not in validation and 'Buffer.' not in validation
validation=validation.replace('let spec=JSON.parse(source);','let spec=JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(source));',1)
code=js.replace('export default Module;','')+'\n'+common+'\n'
code+='const wasmBase64='+json.dumps(base64.b64encode(wasm).decode())+';\n'
code+='''const binaryHash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),x=>x.toString(16).padStart(2,"0")).join("");
let busy=false;
async function solve(source,sourceSha,wasm){
 const wasmSha=await binaryHash(wasm);
 ensure(wasmSha==="9d749c9e04e6c2af502f2748b4f2fc667e10ecb10ed04ecd63148d8a8f001695","wasm");
 ensure(await binaryHash(source)===sourceSha,"source digest");
'''+validation+'''
 const output=new ArrayBuffer(128+4*(verts.length+tris.length)),b=new Uint8Array(output),v=new DataView(output);let o=0;
 b.set(new TextEncoder().encode("BOBMSH01"),o);o+=8;
 for(const hex of [sourceSha,wasmSha]){for(let i=0;i<64;i+=2)b[o++]=parseInt(hex.slice(i,i+2),16)}
 v.setUint32(o,verts.length/3,true);o+=4;v.setUint32(o,tris.length/3,true);o+=4;
 for(const f of [volume,...spec.material.baseColor,spec.material.metallic,spec.material.roughness]){v.setFloat64(o,f,true);o+=8}
 for(const x of verts){v.setFloat32(o,x,true);o+=4}
 for(const i of tris){v.setUint32(o,i,true);o+=4}
 ensure(o===b.length&&o<=480128,"binary cap");return output;
 }finally{m.delete();}
}
self.onmessage=async e=>{
 const d=e.data;
 if(busy){self.postMessage({kind:"held"});return}busy=true;
 try{
  ensure(exact(d,["kind","id","source","sourceSha"])&&d.kind==="run"&&typeof d.id==="string"&&/^[a-f0-9]{32}$/.test(d.id)&&typeof d.source==="string"&&d.source.length<=16384&&typeof d.sourceSha==="string"&&/^[a-f0-9]{64}$/.test(d.sourceSha),"scope");
  const source=new TextEncoder().encode(d.source);ensure(source.length<=16384,"input");
  const wasm=Uint8Array.from(atob(wasmBase64),x=>x.charCodeAt(0));
  const result=await solve(source,d.sourceSha,wasm);
  self.postMessage({kind:"result",id:d.id,sha256:await binaryHash(result),data:result},[result]);
 }catch(_){self.postMessage({kind:"held",id:typeof d?.id==="string"&&/^[a-f0-9]{32}$/.test(d.id)?d.id:""})}
}
'''
(out/'geometry-worker.mjs').write_text(code)
proof={**pins,'worker_sha256':sha(code.encode()),'worker_bytes':len(code.encode()),'wasm_bytes':len(wasm)}
(out/'worker-manifest.json').write_text(json.dumps(proof,sort_keys=True));print(json.dumps(proof,sort_keys=True))
