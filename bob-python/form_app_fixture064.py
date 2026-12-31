import json,subprocess
from form_app064 import HEAD,TAIL,build
Q="Zrob mi formularz HTML: nazwa tekst, ilosc liczba, data wpisu data. Zapisz jako dane.html"
BAD="Zrob mi formularz HTML: nazwa tekst, nazwa liczba. Zapisz jako zly.html"
EXPECTED="Utworzyłem lokalny formularz HTML dane.html"
BODY="nazwa tekst, ilosc liczba, data wpisu data"
CSV='\ufeff"nazwa";"ilosc";"data wpisu"\r\n"\'=2+2";"-2.5";"2026-12-30"\r\n'
def check(raw):
 actual=raw.decode("utf-8")
 assert actual.startswith(HEAD+"const spec=") and actual.endswith(";"+TAIL)
 spec=json.loads(actual[len(HEAD+"const spec="):-len(";"+TAIL)])
 expect=build(BODY)[0].decode("utf-8")
 assert spec==json.loads(expect[len(HEAD+"const spec="):-len(";"+TAIL)])
 js=actual.split("<script>",1)[1].split("</script>",1)[0]
 code=r"""const vm=require('vm'),assert=require('assert');const items={};let downloaded=null,blob=null;
function el(){return {textContent:'',value:'',children:[],appendChild(v){this.children.push(v)},remove(){},click(){},addEventListener(_,fn){this.click=fn}}}
const doc={body:el(),getElementById(id){return items[id]||(items[id]=el())},createElement(){const e=el();Object.defineProperty(e,'id',{set(v){items[v]=e}});return e}};
const URL={createObjectURL(b){blob=b;return 'blob:test'},revokeObjectURL(){}};
vm.runInNewContext(process.argv[1],{document:doc,URL,Blob,setTimeout:()=>0},{timeout:2000});
for(const [i,v] of ['=2+2','-2,5','2026-02-31'].entries())items['field'+i].value=v;
items.add.click();assert.equal(items.status.textContent,'Wybierz datę.');
items.field2.value='2026-12-30';items.add.click();assert.equal(items.status.textContent,'Liczba wpisów: 1');assert.equal(items.rows.children.length,1);
items.export.click();assert.equal(items.status.textContent,'CSV przygotowany: 1 wpisów.');
blob.arrayBuffer().then(raw=>{assert.equal(Buffer.from(raw).toString('utf8'),process.argv[2]);console.log('PASS executable form: invalid date held, entry accepted, formula-neutral CSV and numeric decimal')})"""
 return subprocess.check_output(["node","-e",code,js,CSV],text=True,timeout=10).strip()
