"use strict";
// Fixed audited interpreter. JSON is data, never executed as code.
const Flow=(()=>{
 const abs=n=>n<0n?-n:n;
 function gcd(a,b){a=abs(a);b=abs(b);while(b){[a,b]=[b,a%b]}return a||1n}
 function rat(n,d){if(!d)throw Error("Dzielenie przez zero.");if(d<0n){n=-n;d=-d}const g=gcd(n,d);n/=g;d/=g;if(abs(n).toString().length>48||d.toString().length>48||abs(n)>1000000000000n*d)throw Error("Wynik poza zakresem.");return [n,d]}
 function dec(v){if(typeof v!=="string"||!/^[-]?[0-9]{1,12}(?:[.,][0-9]{1,6})?$/.test(v))throw Error("Wpisz poprawną liczbę.");const t=v.replace(",",".").split("."),d=t[1]?10n**BigInt(t[1].length):1n;return rat(BigInt(t[0])*d+(t[1]?(t[0].startsWith("-")?-1n:1n)*BigInt(t[1]):0n),d)}
 function cmp(a,b){const x=a[0]*b[1]-b[0]*a[1];return x<0n?-1:x>0n?1:0}
 function op(a,b,o){switch(o){case "+":return rat(a[0]*b[1]+b[0]*a[1],a[1]*b[1]);case "-":return rat(a[0]*b[1]-b[0]*a[1],a[1]*b[1]);case "*":return rat(a[0]*b[0],a[1]*b[1]);case "/":return rat(a[0]*b[1],a[1]*b[0]);default:throw Error("Nieobsługiwane działanie.")}}
 function fmt(a){const n=abs(a[0])*1000000n,v=n/a[1]+((n%a[1])*2n>=a[1]?1n:0n),s=v.toString().padStart(7,"0"),tail=s.slice(-6).replace(/0+$/,"");return (a[0]<0n&&v?"-":"")+s.slice(0,-6)+(tail?"."+tail:"")}
 function evaluate(spec,inputs){
  if(!inputs||typeof inputs!=="object"||Array.isArray(inputs))throw Error("Brak danych.");
  const env=Object.create(null),keys=spec.nodes.filter(n=>n.op==="number").map(n=>n.id);
  if(Object.keys(inputs).length!==keys.length||!keys.every(k=>Object.prototype.hasOwnProperty.call(inputs,k)))throw Error("Uzupełnij wszystkie pola.");
  for(const n of spec.nodes){
   if(n.op==="number"){const v=dec(inputs[n.id]);if((n.integer&&v[1]!==1n)||cmp(v,dec(n.min))<0||cmp(v,dec(n.max))>0)throw Error("Niepoprawna wartość: "+n.label);env[n.id]=v}
   else if(n.op==="formula"){const s=[];for(const [k,v] of n.ops){if(k==="v")s.push(env[n.names[Number(v)]]);else if(k==="n")s.push(dec(v));else{const b=s.pop(),a=s.pop();s.push(op(a,b,v))}}if(s.length!==1)throw Error("Błędny wzór.");env[n.id]=s[0]}
   else if(n.op==="compare"){const z=cmp(env[n.left],env[n.right]);env[n.id]=n.relation==="gte"?z>=0:n.relation==="lte"?z<=0:n.relation==="gt"?z>0:n.relation==="lt"?z<0:z===0}
   else if(n.op==="select")env[n.id]=env[n.condition]===true?n.yes:n.no;
   else throw Error("Nieobsługiwany krok.");
  }
  return spec.outputs.map(r=>({label:r.label,value:Array.isArray(env[r.ref])?fmt(env[r.ref]):typeof env[r.ref]==="boolean"?(env[r.ref]?"Tak":"Nie"):env[r.ref]}))
 }
 return {evaluate}
})();
if(typeof module==="object"&&module.exports)module.exports=Flow;
if(typeof document==="object"){
 const spec=JSON.parse(document.getElementById("spec").textContent),fields=document.getElementById("fields"),result=document.getElementById("result"),inputs=Object.create(null);
 function cell(tag,text,parent){const e=document.createElement(tag);e.textContent=text;parent.appendChild(e);return e}
 for(const n of spec.nodes){if(n.op!=="number")continue;const label=cell("label",n.label,fields),box=document.createElement("input");box.inputMode="decimal";box.autocomplete="off";box.maxLength=20;label.appendChild(box);cell("small"," Zakres: "+n.min+" – "+n.max,label);inputs[n.id]=box}
 document.getElementById("calculate").addEventListener("click",()=>{result.replaceChildren();try{const data=Object.create(null);for(const k of Object.keys(inputs))data[k]=inputs[k].value.trim();for(const r of Flow.evaluate(spec,data)){const row=cell("div","",result);cell("strong",r.label+": ",row);cell("span",r.value,row)}}catch(e){cell("p",e.message,result)}})
}
