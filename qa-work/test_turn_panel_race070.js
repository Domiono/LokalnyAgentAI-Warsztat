"use strict";
// Real production inline JS extraction. Only DOM/API doubles and controlled deferred responses.
const fs=require("fs"),assert=require("assert"),vm=require("vm");
const source=fs.readFileSync(process.argv[2],"utf8");
assert(source.includes('id="turn070-enable" type="button" class="secondary" disabled'));
assert(source.includes('id="turn070-disable" type="button" class="secondary" hidden disabled'));
const start=source.indexOf("let turn070Pending="),end=source.indexOf("let pilot070Token=",start);
assert(start>=0&&end>start);
const elems={},calls=[],pending=[];
function el(id){
 if(!elems[id])elems[id]={open:false,hidden:false,disabled:false,textContent:"",removed:0,handlers:{},addEventListener(k,f){this.handlers[k]=f;},replaceChildren(){this.removed++;}};
 return elems[id];
}
el("turn070-enable").disabled=true;
el("turn070-disable").hidden=true;el("turn070-disable").disabled=true;
const context=vm.createContext({el,busy:false,api(name,data){calls.push([name,data]);return new Promise((resolve,reject)=>pending.push({name,resolve,reject}));}});
vm.runInContext(source.slice(start,end),context);
const tick=()=>new Promise(r=>setImmediate(r));
const open=v=>{el("turn070-panel").open=v;el("turn070-panel").handlers.toggle();};
const click=id=>el(id).onclick();
const respond=async(name,value,error=false)=>{const entry=pending.shift();assert(entry&&entry.name===name);(error?entry.reject:entry.resolve)(value);await tick();};
const disableBoth=()=>assert(el("turn070-enable").disabled&&el("turn070-disable").disabled);
(async()=>{
 open(true);disableBoth();assert(/Sprawdzam/.test(el("turn070-status").textContent));
 void click("turn070-enable");assert.equal(calls.length,1);
 open(false);open(true);disableBoth();assert.equal(calls.length,1);
 await respond("turn070_status",{enabled:true,read_enabled:true});
 // Stale status says enabled; fresh status outstanding, no unlock or action.
 disableBoth();assert(el("turn070-disable").hidden);assert.equal(calls.length,2);
 void click("turn070-enable");assert.equal(calls.length,2);
 await respond("turn070_status",{enabled:false,read_enabled:true});
 assert(!el("turn070-enable").disabled&&!el("turn070-enable").hidden&&el("turn070-disable").hidden);
 void click("turn070-enable");disableBoth();assert.equal(context.busy,true);
 void click("turn070-enable");void click("turn070-disable");assert.equal(calls.length,3);
 open(false);open(true);disableBoth();
 await respond("turn070_enable",{enabled:true});assert.equal(calls.length,4);disableBoth();
 await respond("turn070_status",{enabled:false,read_enabled:true});disableBoth();
 // Old mutation's trailing status also ignored; only new status can show disable.
 await respond("turn070_status",{enabled:true,read_enabled:true});assert.equal(context.busy,false);
 assert(el("turn070-enable").hidden&&!el("turn070-disable").hidden&&!el("turn070-disable").disabled);
 open(false);open(true);disableBoth();
 await respond("turn070_status",Error("Brak potwierdzenia"),true);disableBoth();assert.equal(el("turn070-status").textContent,"Brak potwierdzenia");
 void click("turn070-disable");assert.equal(pending.length,0);
 open(false);open(true);await respond("turn070_status",{enabled:true,read_enabled:true});
 void click("turn070-disable");disableBoth();
 await respond("turn070_disable",{enabled:false});assert.equal(el("turn070-choice").removed,1);
 await respond("turn070_status",{enabled:false,read_enabled:true});
 assert(!el("turn070-enable").disabled&&!el("turn070-enable").hidden);
 assert.equal(pending.length,0);assert.equal(calls.filter(([n])=>n==="turn070_enable").length,1);assert.equal(calls.filter(([n])=>n==="turn070_disable").length,1);
 assert(calls.every(([n])=>["turn070_status","turn070_enable","turn070_disable"].includes(n)));
 assert.equal(context.busy,false);console.log("PASS FRAME070_PANEL_RACE old/new status fenced; one explicit enable and disable; errors visible; no peer calls");
})().catch(e=>{console.error(e);process.exitCode=1;});
