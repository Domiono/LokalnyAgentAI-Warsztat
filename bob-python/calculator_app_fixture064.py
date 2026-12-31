import json,re,subprocess
from calculator_app064 import HEAD,TAIL,build
Q="Zrob mi kalkulator HTML: cena razy liczba przez osoby minus rabat. Zapisz jako kalkulator.html"
BAD="Zrob mi kalkulator HTML: cena razy alert(1). Zapisz jako zly.html"
EXPECTED="Utworzyłem działający lokalnie kalkulator HTML kalkulator.html"
FORMULA="cena razy liczba przez osoby minus rabat"
def check(raw):
 actual=raw.decode("utf-8")
 assert actual.startswith(HEAD+"const spec=") and actual.endswith(";"+TAIL)
 spec=json.loads(actual[len(HEAD+"const spec="):-len(";"+TAIL)])
 expect=build(FORMULA)[0].decode("utf-8")
 assert spec==json.loads(expect[len(HEAD+"const spec="):-len(";"+TAIL)])
 assert spec["names"]==["cena","liczba","osoby","rabat"]
 # Run exact trusted generated script against test-only DOM; browser also tested on Windows.
 js=actual.split("<script>",1)[1].split("</script>",1)[0]
 code=r"""const vm=require('vm'),assert=require('assert');const items={};
function el(){return {textContent:'',value:'',appendChild(){},addEventListener(_,fn){this.click=fn}}}
const doc={getElementById(id){return items[id]||(items[id]=el())},createElement(){const e=el();Object.defineProperty(e,'id',{set(v){items[v]=e}});return e}};
vm.runInNewContext(process.argv[1],{document:doc},{timeout:2000});
for(const [i,v] of ['100','3','2','10'].entries())items['field'+i].value=v;
items.calculate.click();assert.equal(items.result.textContent,'140');
items.field2.value='0';items.calculate.click();assert.equal(items.result.textContent,'Nie można dzielić przez zero.');
items.field2.value='2';items.field0.value='10,5';items.calculate.click();assert.equal(items.result.textContent,'5.75');
items.field0.value='';items.calculate.click();assert.equal(items.result.textContent,'Uzupełnij wszystkie pola liczbami.');
console.log('PASS executable local calculator: 140, division by zero, decimal comma, missing value')"""
 return subprocess.check_output(["node","-e",code,js],text=True,timeout=10).strip()
