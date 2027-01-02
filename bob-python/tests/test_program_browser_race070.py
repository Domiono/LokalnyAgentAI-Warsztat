"""Deterministic JS event-order test, not a claim of actual browser/DPAPI."""
import json,shutil,subprocess,tempfile,unittest
from html.parser import HTMLParser
from pathlib import Path
import program_pilot_panel070 as panel
from gui import PAGE
class Markup(HTMLParser):
 def __init__(self):super().__init__();self.ids={};self.stack=[];self.status_parent=None;self.ceiling_tags=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs);i=d.get('id')
  if i:
   self.ids[i]={'hidden':'hidden' in d,'disabled':'disabled' in d}
   if i=='pg-status':self.status_parent=tuple(x[1] for x in self.stack)
   if i=='turn-ceiling071':self.ceiling_tags.append(tag)
  if tag not in ('input','br','hr','img','meta','link'):self.stack.append((tag,i))
 def handle_endtag(self,tag):
  for j in range(len(self.stack)-1,-1,-1):
   if self.stack[j][0]==tag:self.stack=self.stack[:j];break
PRE=r'''
const assert=require("node:assert/strict");const nodes=new Map();
for(const [id,attrs] of Object.entries(MARKUP)){nodes.set(id,{...attrs,value:"",children:[],textContent:"",replaceChildren(){this.children=[]},append(x){this.children.push(x)},addEventListener(k,f){this[k]=f}})}
const el=id=>nodes.get(id);const chatField059={value:""};let busy=false;let calls=[],resolveStatus,failEnable=false;
function api(name,data={}){calls.push(name);if(name.endsWith("_status"))return new Promise(r=>resolveStatus=r);if(name.endsWith("_enable"))return failEnable?Promise.reject(Error("Nie potwierdziłem prywatnego klucza.")):Promise.resolve({enabled:true,saved:[]});throw Error(name);}
const chatSnapshot068=()=>false,chatRender=()=>{};
function click(id){const e=el(id);if(!e.disabled)return e.onclick();}
async function ticks(){await new Promise(r=>setImmediate(r));}
'''
POST=r'''
(async()=>{
 el("pg070").open=true;el("pg070").toggle();
 assert.deepEqual(calls,["pilot070_program_status"]);
 assert.equal(el("pg-enable").disabled,true);
 click("pg-enable");assert.deepEqual(calls,["pilot070_program_status"]);
 resolveStatus({enabled:false,saved:[]});await ticks();
 assert.equal(el("pg-enable").disabled,false);assert.equal(el("pg-controls").hidden,true);
 failEnable=true;await click("pg-enable");
 assert.equal(el("pg-controls").hidden,true);assert.match(el("pg-status").textContent,/Nie potwierdziłem/);assert.equal(el("pg-enable").disabled,false);
 failEnable=false;await click("pg-enable");
 assert.deepEqual(calls,["pilot070_program_status","pilot070_program_enable","pilot070_program_enable"]);
 assert.equal(el("pg-controls").hidden,false);assert.equal(el("pg-enable").hidden,true);assert.equal(el("pg-status").textContent,"Test lokalny włączony.");
 console.log("PASS exact async status/enable ordering and visible enable error");
})().catch(e=>{console.error(e);process.exit(1)});
'''
class Test(unittest.TestCase):
 def test_program_panel_status_gates_enable(self):
  self.assertIsNotNone(shutil.which('node'),'Node required for actual script ordering QA')
  # Match Handler.do_GET assembly: program panel now uses one outer
  # conversation-ceiling control, not a node invented by this JS mock.
  self.assertEqual(PAGE.count("PROGRAM_PILOT_PANEL070"),1)
  markup=Markup();markup.feed(PAGE.replace("PROGRAM_PILOT_PANEL070",panel.HTML).replace("PROGRAM_PILOT_JS070",panel.JS))
  self.assertEqual(markup.ceiling_tags,["select"])
  self.assertTrue(markup.ids['pg-enable']['disabled'])
  self.assertNotIn('pg-controls',markup.status_parent)
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'script.js';f.write_text(PRE.replace('MARKUP',json.dumps(markup.ids))+panel.JS+POST,encoding='utf-8')
   r=subprocess.run(['node',str(f)],capture_output=True,timeout=10)
   self.assertEqual(r.returncode,0,r.stderr.decode('utf-8',errors='replace')[-8192:])
   self.assertIn(b'PASS exact async status/enable ordering',r.stdout)
