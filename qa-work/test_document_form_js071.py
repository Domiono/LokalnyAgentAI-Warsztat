"""Actual JS logic in a bounded fake DOM; not browser rendering/interaction."""
import subprocess,tempfile,pathlib
from program_pilot_panel070 import JS
PRE=r'''
class Element{
 constructor(tag){this.tagName=tag;this.children=[];this.value="";this.checked=false;this.hidden=false;this.disabled=false;this.textContent="";this.events={};}
 append(...c){for(const x of c){this.children.push(x);x.parentElement=this;if(this.tagName==="select"&&this.children.length===1)this.value=x.value;}}
 setAttribute(k,v){this[k]=v;}
 addEventListener(k,v){this.events[k]=v;}
 querySelectorAll(tag){let out=[];for(const c of this.children){if(c.tagName===tag)out.push(c);out.push(...c.querySelectorAll(tag));}return out;}
 querySelector(tag){return this.querySelectorAll(tag)[0]||null;}
 replaceChildren(){this.children=[];}
}
const all=new Map();const el=(id)=>{if(!all.has(id))all.set(id,new Element("div"));return all.get(id);};
const document={createElement:(tag)=>new Element(tag)};
let busy=false,token="test",chatField059={value:""};
const assert=require("node:assert/strict");
'''
POST=r'''
pgDocForm();assert.equal(pg("doc-fields").children.length,1);
let a=pg("doc-fields").children[0];a.querySelector("input").value="Raport";a.querySelectorAll("select")[0].value="docx";
pgDocField();let b=pg("doc-fields").children[1];b.querySelector("input").value="Inwentarz";b.querySelectorAll("select")[0].value="csv";b.querySelectorAll("select")[1].value="semicolon";
pgDocOp();let o=pg("doc-ops").children[0];o.querySelectorAll("select")[0].value="lines";o.querySelectorAll("select")[1].value="f1";
pgDocOp();o=pg("doc-ops").children[1];o.querySelectorAll("select")[0].value="where";o.querySelectorAll("select")[1].value="f2";o.querySelectorAll("input")[0].value="Stan";o.querySelectorAll("input")[1].value="Oddany";o.querySelectorAll("input")[2].checked=true;o.querySelectorAll("select")[2].value="equals";
pgDocOp();o=pg("doc-ops").children[2];o.querySelectorAll("select")[0].value="columns";o.querySelectorAll("select")[1].value="r2";o.querySelector("textarea").value="Nazwa\nCena";
pgDocOut();let q=pg("doc-outputs").children[0];q.querySelector("input").value="Tabela";q.querySelectorAll("select")[0].value="r3";q.querySelectorAll("select")[1].value="csv";
pgDocOut();q=pg("doc-outputs").children[1];q.querySelector("input").value="Tekst";q.querySelectorAll("select")[0].value="r1";q.querySelectorAll("select")[1].value="txt";
pg("doc-title").value="Kontrola";
assert.deepEqual(pgReadDoc(),{profile:"documents",title:"Kontrola",inputs:[{label:"Raport",format:"docx"},{label:"Inwentarz",format:"csv",separator:"semicolon"}],operations:[{op:"lines",input:"f1"},{op:"where",input:"f2",column:"Stan",literal:"Oddany",match:"equals",case_sensitive:true},{op:"columns",input:"r2",columns:["Nazwa","Cena"]}],outputs:[{label:"Tabela",ref:"r3",export:"csv"},{label:"Tekst",ref:"r1",export:"txt"}]});
pgToken="old";pgGraph="g";pgSource="s";pg("discard").hidden=false;pg("doc-form").events.input();
assert.equal(pgToken,"old");assert.equal(pgGraph,null);assert.equal(pgSource,null);assert.equal(pg("select").hidden,true);assert.equal(pg("keep").hidden,true);assert.equal(pg("discard").hidden,false);
console.log("PASS actual JS document form graph serialization and stale visible review invalidation in fake DOM; no browser claim");
'''
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td)/'test.js';p.write_text(PRE+JS+POST,encoding='utf-8')
 subprocess.run(['node',str(p)],check=True)
