(()=>{const E=id=>document.getElementById(id),P="geometry070-",p=id=>E(P+id),rows=[],rays=[];let draft=null,review=null;
 function num(parent,label,value){let l=document.createElement("label"),i=document.createElement("input");l.textContent=label;i.type="number";i.step="any";i.value=String(value);i.setAttribute("aria-label",label);l.append(i);parent.append(l);return i}
 function pick(parent,label,options){let l=document.createElement("label"),s=document.createElement("select");l.textContent=label;s.setAttribute("aria-label",label);for(const [v,t] of options){let o=document.createElement("option");o.value=v;o.textContent=t;s.append(o)}l.append(s);parent.append(l);return s}
 function triple(parent,name,defaults){return ["X","Y","Z"].map((x,i)=>num(parent,name+" "+x+" (cm)",defaults[i]))}
 function value(i){if(!i.value.trim()||!Number.isFinite(i.valueAsNumber))throw Error("Uzupełnij wszystkie liczby.");return i.valueAsNumber}
 function vals(x){return x.map(value)}
 function section(parent,title){let d=document.createElement("fieldset"),l=document.createElement("legend");l.textContent=title;d.append(l);parent.append(d);return d}
 function addPart(){if(rows.length>=6)return;let base=rows.length===0,e=section(p("parts"),base?"Bryła początkowa":"Kolejna bryła"),o=base?null:pick(e,"Działanie",[["union","Dodaj"],["difference","Wytnij"],["intersection","Część wspólna"]]),s=pick(e,"Kształt",[["box","Prostopadłościan"],["sphere","Kula"],["cylinder","Walec / stożek"]]),note=document.createElement("p");e.append(note);
  let dims=["A","B","C"].map(x=>num(e,"Wymiar "+x+" (cm)",base?40:10)),center=triple(e,"Środek",[0,0,0]);function labels(){note.textContent=s.value==="box"?"A/B/C = szerokość/głębokość/wysokość.":s.value==="sphere"?"A = promień kuli.":"A = wysokość, B/C = promienie dolny/górny." ;dims[1].disabled=dims[2].disabled=s.value==="sphere"}s.onchange=labels;labels();rows.push({e,o,s,dims,center})}
 function addRay(){if(rays.length>=8)return;let e=section(p("checks"),"Pionowa kontrola od punktu ponad modelem"),origin=triple(e,"Początek",[0,0,50]),mode=pick(e,"Co ma być pod punktem?",[["hit","Pierwsza powierzchnia"],["clear","Wolny przelot"]]),dist=num(e,"Oczekiwana odległość (cm)",30);mode.onchange=()=>dist.disabled=mode.value==="clear";rays.push({e,origin,mode,dist})}
 addPart();addRay();let material=["Czerwony","Zielony","Niebieski","Metaliczność","Szorstkość"].map((x,i)=>num(p("material"),x+" (0–100%)",[37,52,63,12,70][i]));
 let lo=triple(p("bounds"),"Najniższy punkt",[-20,-20,-20]),hi=triple(p("bounds"),"Najwyższy punkt",[20,20,20]),holes=num(p("bounds"),"Liczba otworów przelotowych",0);
 function payload(){return {parts:rows.map(r=>({form:r.s.value,op:r.o?r.o.value:"base",dimensions_cm:r.s.value==="sphere"?[value(r.dims[0]),0,0]:vals(r.dims),center_cm:vals(r.center)})),material:vals(material),min_cm:vals(lo),max_cm:vals(hi),holes:value(holes),checks:rays.map(r=>({origin_cm:vals(r.origin),clear:r.mode.value==="clear",distance_cm:r.mode.value==="clear"?0:value(r.dist)}))}}
 function reset(){draft=null;review=null;p("summary").textContent="";p("select").hidden=true;p("save").hidden=true;p("preview").hidden=true;p("preview").removeAttribute("src")}
 function show(s){p("status").textContent=s}
 let known=false,available=false,enabled=false,loading=false,running=false,refresh=false,panelEpoch=0;
 function controls(){p("enable").disabled=running||loading||!known||!available;p("disable").disabled=running||loading||!known||!enabled}
 function apply(x){if(typeof x.enabled!=="boolean"||typeof x.available!=="boolean")throw Error("Nie potwierdziłem lokalnego warsztatu.");known=true;available=x.available;enabled=x.enabled;p("enable").hidden=enabled;p("controls").hidden=!enabled;if(!available)show("Brak potwierdzonego lokalnego silnika geometrii.")}
 async function readStatus(){
  if(!p("panel").open)return;if(loading||running){refresh=true;return}
  loading=true;known=false;controls();const epoch=panelEpoch;
  try{const x=await api("pilot070_geometry_status",{});if(epoch===panelEpoch&&p("panel").open)apply(x)}
  catch(e){if(epoch===panelEpoch&&p("panel").open)show(e.message)}
  finally{loading=false;controls();const again=refresh;refresh=false;if(again&&p("panel").open)void readStatus()}
 }
 async function task(fn){
  if(busy||running||loading||!known)return;
  busy=true;running=true;const locked=Array.from(p("controls").querySelectorAll("input,select,button"),e=>[e,e.disabled]);
  for(const [e] of locked)e.disabled=true;controls();
  try{await fn()}catch(e){reset();show(e.message)}finally{
   for(const [e,was] of locked)e.disabled=was;running=false;busy=false;controls();if(refresh&&p("panel").open){refresh=false;void readStatus()}
  }
 }
 p("panel").addEventListener("toggle",()=>{panelEpoch++;known=false;controls();if(p("panel").open)void readStatus()});
 p("enable").onclick=()=>task(async()=>{if(!confirm("Włączyć lokalny test modelowania? Bez internetu i zapisu w projekcie."))return;let x=await api("pilot070_geometry_enable",{confirmation:true});if(x.enabled!==true)throw Error("Nie potwierdziłem włączenia.");apply({available,enabled:true})});
 p("disable").onclick=()=>task(async()=>{let x=await api("pilot070_geometry_disable",{confirmation:true});if(x.enabled!==false)throw Error("Nie potwierdziłem wyłączenia.");reset();apply({available,enabled:false})});
 p("add").onclick=addPart;p("remove").onclick=()=>{if(rows.length>1)rows.pop().e.remove()};p("add-check").onclick=addRay;p("remove-check").onclick=()=>{if(rays.length>1)rays.pop().e.remove()};
 function changed(){if(draft||review){reset();show("Formularz zmieniony. Sprawdź nowy plan.");}}
 p("controls").addEventListener("input",changed);p("controls").addEventListener("change",changed);
 for(const id of ["add","remove","add-check","remove-check"]){p(id).addEventListener("click",changed);}
 p("prepare").onclick=()=>task(async()=>{reset();let x=await api("pilot070_geometry_prepare",{form:payload()});draft=x.token;p("summary").textContent=x.summary;p("select").hidden=false;show("Sprawdź plan. Niczego jeszcze nie utworzyłem.")});
 p("select").onclick=()=>task(async()=>{if(!draft||!confirm("Uruchomić dokładnie pokazany plan lokalnie?"))return;let t=draft;draft=null;p("select").hidden=true;show("Tworzę i weryfikuję geometrię…");let x=await api("pilot070_geometry_select",{token:t,confirmation:true});review={token:x.token,sha:x.sha};p("summary").textContent=x.summary;p("preview").src="data:image/png;base64,"+x.preview64;p("preview").hidden=false;p("save").hidden=false;show("Zweryfikowany kandydat; zapis wymaga osobnego kliknięcia.")});
 p("discard").onclick=()=>task(async()=>{const t=review?review.token:draft;if(t)await api("pilot070_geometry_discard",{token:t,confirmation:true});reset();show("Odrzucono. Niczego nie zapisano.")});
 p("save").onclick=()=>task(async()=>{if(!review||!confirm("Pobrać dokładnie ten zweryfikowany GLB?"))return;let t=review;review=null;p("save").hidden=true;let x=await api("pilot070_geometry_export",{...t,confirmation:true});let raw=Uint8Array.from(atob(x.glb64),v=>v.charCodeAt(0)),u=URL.createObjectURL(new Blob([raw],{type:"model/gltf-binary"})),a=document.createElement("a");a.href=u;a.download=x.filename;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);show("Przekazano zweryfikowane bajty do pobrania. Sprawdź zapis w przeglądarce.")});
})();
