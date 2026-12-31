import fs from 'node:fs';
import crypto from 'node:crypto';
import Module from './package/manifold.js';
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const fail=s=>{throw Error(s)};
const ensure=(x,s)=>{if(!x)fail(s)};
const validNum=(x,min,max)=>typeof x==='number'&&Number.isFinite(x)&&x>=min&&x<=max;
const vec=(x,min,max)=>Array.isArray(x)&&x.length===3&&x.every(y=>validNum(y,min,max));
const exact=(x,keys)=>x&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).sort().join(',')===keys.sort().join(',');
const js=fs.readFileSync(new URL('./package/manifold.js',import.meta.url));
const wasm=fs.readFileSync(new URL('./package/manifold.wasm',import.meta.url));
ensure(digest(js)==='9219875177004a22843907ab8614dcc90f92e615f875a3d92d4ee928c0d6a56d','JS digest');
ensure(digest(wasm)==='9d749c9e04e6c2af502f2748b4f2fc667e10ecb10ed04ecd63148d8a8f001695','WASM digest');
const bounded=Buffer.alloc(16385);let consumed=0;
while(consumed<bounded.length){const n=fs.readSync(0,bounded,consumed,bounded.length-consumed,null);if(!n)break;consumed+=n}
ensure(consumed<=16384,'request too large');
let source=bounded.subarray(0,consumed);
let spec=JSON.parse(source);
ensure(exact(spec,['schema','units','material','shape'])&&spec.schema==='bob.csg.1'&&spec.units==='m','schema');
ensure(exact(spec.material,['baseColor','metallic','roughness'])&&vec(spec.material.baseColor,0,1)&&validNum(spec.material.metallic,0,1)&&validNum(spec.material.roughness,0,1),'material');
let count=0,est=0;
function validate(s,depth){
 ensure(depth<=7&&++count<=40,'tree limit');
 switch(s?.op){
 case 'box':ensure(exact(s,['op','size'])&&vec(s.size,0.005,5),'box');est+=12;break;
 case 'sphere':ensure(exact(s,['op','radius','segments'])&&validNum(s.radius,.005,2.5)&&Number.isInteger(s.segments)&&s.segments>=12&&s.segments<=48&&s.segments%4===0,'sphere');est+=s.segments*s.segments*2;break;
 case 'cylinder':ensure(exact(s,['op','height','radiusLow','radiusHigh','segments'])&&validNum(s.height,.005,5)&&validNum(s.radiusLow,.005,2.5)&&validNum(s.radiusHigh,0,2.5)&&Number.isInteger(s.segments)&&s.segments>=12&&s.segments<=64&&s.segments%4===0,'cylinder');est+=4*s.segments;break;
 case 'translate':case 'rotate':case 'scale':ensure(exact(s,['op','value','shape'])&&vec(s.value,s.op==='scale'?.1:s.op==='rotate'?-360:-5,s.op==='scale'?5:s.op==='rotate'?360:5),'transform');validate(s.shape,depth+1);break;
 case 'union':case 'difference':case 'intersection':ensure(exact(s,['op','shapes'])&&Array.isArray(s.shapes)&&s.shapes.length>=2&&s.shapes.length<=8,'boolean');for(let c of s.shapes)validate(c,depth+1);break;
 default:fail('unknown operation');
 }
 ensure(est<=16000,'estimated triangle budget');
}
validate(spec.shape,0);
const mod=await Module({wasmBinary:wasm});mod.setup();const M=mod.Manifold;
const checked=m=>{try{ensure(m.status()==='NoError'&&m.numTri()>0&&m.numTri()<=20000,'invalid/empty/large intermediate');return m}catch(e){m.delete();throw e}};
function build(s){
 let m,children=[];
 try{
 switch(s.op){
 case 'box':return checked(M.cube(s.size,true));
 case 'cylinder':return checked(M.cylinder(s.height,s.radiusLow,s.radiusHigh,s.segments,true));
 case 'sphere':return checked(M.sphere(s.radius,s.segments));
 case 'translate':case 'rotate':case 'scale':children.push(build(s.shape));return checked(children[0][s.op](s.value));
 default:for(let c of s.shapes)children.push(build(c));return checked(M[s.op](children));
 }
 }finally{for(let c of children)c.delete()}
}
let m=build(spec.shape);try{
 const mesh=m.getMesh();ensure(mesh.numProp===3,'unexpected properties');
 const verts=Array.from(mesh.vertProperties),tris=Array.from(mesh.triVerts);
 ensure(verts.length<=60000&&tris.length<=60000&&verts.every(x=>Number.isFinite(x)&&Math.abs(x)<=15),'receipt bounds');
 let volume=m.volume();
 ensure(Number.isFinite(volume)&&volume>1e-10,'volume');
 const receipt={schema:'bob.csg.receipt.1',source_sha256:digest(source),wasm_sha256:digest(wasm),material:spec.material,vertices:verts,triangles:tris,reported_volume:volume};
 if(process.argv[2]==='--binary'){
  const b=Buffer.alloc(8+32+32+4+4+8+5*8+4*(verts.length+tris.length));let o=0;
  b.write('BOBMSH01',o,'ascii');o+=8;
  Buffer.from(receipt.source_sha256,'hex').copy(b,o);o+=32;
  Buffer.from(receipt.wasm_sha256,'hex').copy(b,o);o+=32;
  b.writeUInt32LE(verts.length/3,o);o+=4;b.writeUInt32LE(tris.length/3,o);o+=4;
  for(let f of [volume,...spec.material.baseColor,spec.material.metallic,spec.material.roughness]){b.writeDoubleLE(f,o);o+=8}
  for(let x of verts){b.writeFloatLE(x,o);o+=4}
  for(let i of tris){b.writeUInt32LE(i,o);o+=4}
  ensure(o===b.length,'binary size');process.stdout.write(b);
 }else process.stdout.write(JSON.stringify(receipt)+'\n');
}finally{m.delete();}

console.error("RSS_KB="+process.resourceUsage().maxRSS);
