"""Actual collection JS in a bounded fake DOM, no browser claim."""
import subprocess,tempfile,pathlib
from program_pilot_panel070 import JS
PRE=r'''
class Element{
 constructor(tag){this.tagName=tag;this.children=[];this.value="";this.checked=false;this.hidden=false;this.disabled=false;this.textContent="";this.events={};}
 append(...c){for(const x of c){this.children.push(x);x.parentElement=this;if(this.tagName==="select"&&this.children.length===1)this.value=x.value;}}
 setAttribute(k,v){this[k]=v;}
 addEventListener(k,v){this.events[k]=v;}
 querySelectorAll(tag){let out=[];for(const c of this.children){if(c.tagName===tag||tag.startsWith("input[type=")&&c.tagName==="input"&&tag==="input[type="+c.type+"]")out.push(c);out.push(...c.querySelectorAll(tag));}return out;}
 querySelector(tag){return this.querySelectorAll(tag)[0]||null;}
 replaceChildren(){this.children=[];}
}
const all=new Map();const el=(id)=>{if(!all.has(id))all.set(id,new Element("div"));return all.get(id);};
const document={createElement:(tag)=>new Element(tag)};
let busy=false,token="test",chatField059={value:""};
const assert=require("node:assert/strict");
'''
POST=r'''
pgCollectionForm();assert.equal(pgProfile,"collection");assert.equal(pg("collection-fields").children.length,1);
let f=pg("collection-fields").children[0];f.querySelector("input").value="Rower";pgCollectionTyped(false);f=pg("collection-fields").children[1];f.querySelector("input").value="Data";f.querySelector("select").value="data";
pgCollectionTyped(false);f=pg("collection-fields").children[2];f.querySelector("input").value="Opłata";f.querySelector("select").value="liczba";
pgCollectionTyped(true);pg("collection-params").children[0].querySelector("input").value="Szukany rower";
pgCollectionOp();let o=pg("collection-ops").children[0];let s=o.querySelectorAll("select");s[0].value="where";s[1].value="records";s[2].value="f1";s[3].value="p1";s[4].value="contains";
pgCollectionOp();o=pg("collection-ops").children[1];s=o.querySelectorAll("select");s[0].value="sort";s[1].value="r1";s[2].value="f2";s[5].value="asc";
pgCollectionOp();o=pg("collection-ops").children[2];s=o.querySelectorAll("select");s[0].value="columns";s[1].value="r2";let checks=o.querySelectorAll("input[type=checkbox]");checks[0].checked=true;checks[2].checked=true;
pgCollectionOp();o=pg("collection-ops").children[3];s=o.querySelectorAll("select");s[0].value="sum";s[1].value="r1";s[2].value="f3";
pgCollectionOut();let q=pg("collection-outputs").children[0];q.querySelector("input").value="Najstarsze";q.querySelectorAll("select")[0].value="r3";q.querySelectorAll("select")[1].value="csv";
pgCollectionOut();q=pg("collection-outputs").children[1];q.querySelector("input").value="Łącznie";q.querySelectorAll("select")[0].value="r4";q.querySelectorAll("select")[1].value="txt";
pg("collection-title").value="Rejestr przeglądów";
assert.deepEqual(pgReadCollection(),{profile:"collection",title:"Rejestr przeglądów",fields:[{label:"Rower",type:"tekst"},{label:"Data",type:"data"},{label:"Opłata",type:"liczba"}],parameters:[{label:"Szukany rower",type:"tekst"}],operations:[{op:"where",input:"records",field:"f1",parameter:"p1",relation:"contains"},{op:"sort",input:"r1",field:"f2",direction:"asc"},{op:"columns",input:"r2",fields:["f1","f3"]},{op:"sum",input:"r1",field:"f3"}],outputs:[{label:"Najstarsze",ref:"r3",export:"csv"},{label:"Łącznie",ref:"r4",export:"txt"}]});
let caps=pg("capability-list").querySelectorAll("input[type=checkbox]");caps[0].checked=true;caps[1].checked=true;assert.deepEqual(pgChosenCapabilities(),["where","sort"]);
pgToken="old";pgGraph="g";pgSource="s";pg("discard").hidden=false;pg("goal").events.input();
assert.equal(pgToken,"old");assert.equal(pgGraph,null);assert.equal(pgSource,null);assert.equal(pg("select").hidden,true);assert.equal(pg("keep").hidden,true);assert.equal(pg("discard").hidden,false);
pgDocForm();assert.equal(pgProfile,"documents");assert.deepEqual(pgChosenCapabilities(),[]);
console.log("PASS actual JS collection form serialization, selected high-level capabilities and stale review invalidation, fake DOM only");
'''
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td)/'test.js';p.write_text(PRE+JS+POST,encoding='utf-8')
 subprocess.run(['node',str(p)],check=True)
