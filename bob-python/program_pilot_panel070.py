"""Static markup/script injected within existing nonce-bearing local Bob page."""
HTML='''<details id="pg070"><summary>Tworzenie programu (test lokalny)</summary><button id="pg-enable" disabled>Włącz test</button><p id="pg-status" aria-live="polite"></p><div id="pg-controls" hidden><label>Cel programu<textarea id="pg-goal"></textarea></label><button id="pg-prepare">Zaproponuj plan</button><button id="pg-disable">Wyłącz test</button><button id="pg-numeric-toggle">Program liczbowy</button><button id="pg-doc-toggle">Program do dokumentów</button><div id="pg-form" hidden><label>Nazwa programu<input id="pg-title"></label><div id="pg-fields"></div><button id="pg-add">Dodaj pole</button><div id="pg-operations"></div><button id="pg-op">Dodaj działanie</button><button id="pg-manual">Pokaż plan formularza</button></div><div id="pg-doc-form" hidden><label>Nazwa programu dokumentów<input id="pg-doc-title"></label><p>Wybierz rodzaje plików, kolejne działania i wyniki. Pliki otworzysz dopiero w gotowej aplikacji.</p><div id="pg-doc-fields"></div><button id="pg-doc-add">Dodaj dokument</button><div id="pg-doc-ops"></div><button id="pg-doc-op">Dodaj krok dokumentów</button><div id="pg-doc-outputs"></div><button id="pg-doc-output">Dodaj wynik dokumentów</button><button id="pg-doc-manual">Pokaż plan dokumentów</button></div><pre id="pg-preview"></pre><button id="pg-select" hidden>Przygotuj źródła</button><button id="pg-keep" hidden>Zachowaj źródła</button><button id="pg-discard" hidden>Odrzuć plan</button><div id="pg-saved"></div></div></details>'''
JS=r'''
let pgToken=null,pgGraph=null,pgSource=null,pgReady=false;
const pg=(id)=>el("pg-"+id);
function pgText(t){pg("status").textContent=t;}
function pgLock(on){for(const id of ["enable","disable","prepare","manual","select","keep","discard","add","op","numeric-toggle","doc-toggle","doc-add","doc-op","doc-output","doc-manual"])pg(id).disabled=on||!pgReady;}
function pgReset(){pgToken=pgGraph=pgSource=null;for(const x of ["select","keep","discard"])pg(x).hidden=true;pg("preview").textContent="";}
function pgInput(parent,title,type="text"){const l=document.createElement("label"),a=document.createElement("input");l.textContent=title;a.type=type;a.setAttribute("aria-label",title);l.append(a);parent.append(l);return a;}
function pgSelect(parent,label,options){const l=document.createElement("label"),s=document.createElement("select");l.textContent=label;s.setAttribute("aria-label",label);for(const [v,t] of options){const o=document.createElement("option");o.value=v;o.textContent=t;s.append(o);}l.append(s);parent.append(l);return s;}
function pgAdd(){const p=pg("fields"),i=p.children.length+1;if(i>6||pg("operations").children.length)return;const d=document.createElement("fieldset");pgInput(d,"Nazwa pola "+i);pgInput(d,"Minimum pola "+i).value="0";pgInput(d,"Maksimum pola "+i).value="1000";pgInput(d,"Całkowite pole "+i,"checkbox");pgInput(d,"Pokaż pole "+i+" w wynikach","checkbox");p.append(d);}
function pgOp(){const p=pg("operations"),i=p.children.length+1;if(i>12)return;const ds=[...pg("fields").children],ops=[...p.children];const opts=ds.map((d,k)=>["p"+(k+1),d.querySelector("input").value||"Pole "+(k+1)]);ops.forEach((d,k)=>{if(["+","-","*","/"].includes(d.querySelectorAll("select")[1].value))opts.push(["r"+(k+1),d.querySelector("input").value||"Działanie "+(k+1)])});const d=document.createElement("fieldset");pgInput(d,"Nazwa działania "+i);pgSelect(d,"Pierwsze pole działania "+i,opts);pgSelect(d,"Operator działania "+i,[["+","+"],["-","−"],["*","×"],["/","÷"],["gte","≥"],["lte","≤"],["gt",">"],["lt","<"],["eq","="]]);pgSelect(d,"Drugie pole działania "+i,opts);pgInput(d,"Tekst jeśli prawda "+i);pgInput(d,"Tekst jeśli fałsz "+i);pgInput(d,"Pokaż działanie "+i+" w wynikach","checkbox").checked=true;p.append(d);}
pg("add").onclick=pgAdd;pg("op").onclick=pgOp;
function pgForm(){pg("doc-form").hidden=true;pg("form").hidden=false;if(!pg("fields").children.length){pgAdd();pgAdd();}}
function pgReadForm(){let outputs=[],inputs=[],operations=[];[...pg("fields").children].forEach((d,k)=>{const a=d.querySelectorAll("input");inputs.push({label:a[0].value,min:a[1].value,max:a[2].value,integer:a[3].checked});if(a[4].checked)outputs.push("p"+(k+1));});[...pg("operations").children].forEach((d,k)=>{const a=d.querySelectorAll("input"),s=d.querySelectorAll("select");operations.push({label:a[0].value,left:s[0].value,operator:s[1].value,right:s[2].value,yes:a[1].value,no:a[2].value});if(a[3].checked)outputs.push("r"+(k+1));});return {title:pg("title").value,inputs,operations,outputs};}

function pgDocField(){
 const root=pg("doc-fields"),i=root.children.length+1;if(i>2||pg("doc-ops").children.length||pg("doc-outputs").children.length)return;
 const d=document.createElement("fieldset");pgInput(d,"Nazwa dokumentu "+i);
 const type=pgSelect(d,"Format dokumentu "+i,[["docx","DOCX – tylko treść"],["text","TXT"],["csv","CSV"]]);
 const separator=pgSelect(d,"Separator CSV "+i,[["semicolon","Średnik"],["comma","Przecinek"],["tab","Tabulator"]]);
 const update=()=>{separator.parentElement.hidden=type.value!=="csv";};type.onchange=update;update();root.append(d);
}
function pgDocRefs(){
 const refs=[...pg("doc-fields").children].map((d,k)=>["f"+(k+1),d.querySelector("input").value||"Dokument "+(k+1)]);
 [...pg("doc-ops").children].forEach((d,k)=>refs.push(["r"+(k+1),"Krok "+(k+1)]));return refs;
}
function pgDocArea(parent,title){const l=document.createElement("label"),a=document.createElement("textarea");l.textContent=title;a.setAttribute("aria-label",title);l.append(a);parent.append(l);return a;}
function pgDocOp(){
 const root=pg("doc-ops"),i=root.children.length+1;if(pg("doc-fields").children.length+i>12||pg("doc-outputs").children.length)return;
 const refs=pgDocRefs();if(!refs.length)return;const d=document.createElement("fieldset");
 const op=pgSelect(d,"Działanie dokumentu "+i,[["lines","Podziel tekst na wiersze"],["filter_lines","Filtruj wiersze tekstu"],["where","Filtruj tabelę"],["columns","Wybierz kolumny tabeli"],["take","Pierwsze pozycje"],["count","Policz pozycje"],["join","Połącz wiersze"]]);
 pgSelect(d,"Źródło kroku "+i,refs);
 const column=pgInput(d,"Kolumna filtra "+i),literal=pgInput(d,"Szukany tekst "+i);
 const match=pgSelect(d,"Dopasowanie "+i,[["contains","Zawiera"],["equals","Równa się"]]);
 const cs=pgInput(d,"Rozróżniaj wielkość liter "+i,"checkbox");
 const columns=pgDocArea(d,"Kolumny wyboru "+i+" (jedna w wierszu)"),limit=pgInput(d,"Liczba pozycji "+i,"number");limit.value="10";limit.min="1";limit.max="1000";
 const sep=pgSelect(d,"Połącz wiersze "+i,[["newline","Nową linią"],["space","Spacją"]]);
 const controls=[[column,["where"]],[literal,["where","filter_lines"]],[match,["where","filter_lines"]],[cs,["where","filter_lines"]],[columns,["columns"]],[limit,["take"]],[sep,["join"]]];
 const update=()=>{for(const [x,allowed] of controls)x.parentElement.hidden=!allowed.includes(op.value);};op.onchange=update;update();root.append(d);
}
function pgDocOut(){
 const root=pg("doc-outputs"),i=root.children.length+1;if(i>6)return;const refs=pgDocRefs();if(!refs.length)return;
 const d=document.createElement("fieldset");pgInput(d,"Nazwa wyniku dokumentów "+i);pgSelect(d,"Źródło wyniku dokumentów "+i,refs);pgSelect(d,"Zapis wyniku dokumentów "+i,[["none","Tylko podgląd"],["txt","Nowy plik TXT"],["csv","Nowy plik CSV"]]);root.append(d);
}
function pgInvalidateDoc(){if(!pgToken)return;pgGraph=pgSource=null;pg("select").hidden=true;pg("keep").hidden=true;pg("preview").textContent="Formularz zmieniony. Pokaż i sprawdź nowy plan przed utworzeniem źródeł.";pgText("Poprzedni plan nie odpowiada bieżącym polom.");}
function pgDocForm(){pgInvalidateDoc();pg("form").hidden=true;pg("doc-form").hidden=false;if(!pg("doc-fields").children.length)pgDocField();}
pg("doc-form").addEventListener("input",pgInvalidateDoc);pg("doc-form").addEventListener("change",pgInvalidateDoc);
function pgReadDoc(){
 const inputs=[...pg("doc-fields").children].map(d=>{const sel=d.querySelectorAll("select"),f={label:d.querySelector("input").value,format:sel[0].value};if(f.format==="csv")f.separator=sel[1].value;return f;});
 const operations=[...pg("doc-ops").children].map(d=>{const sel=d.querySelectorAll("select"),a=d.querySelectorAll("input"),o={op:sel[0].value,input:sel[1].value};
  if(o.op==="where")o.column=a[0].value;
  if(["where","filter_lines"].includes(o.op)){o.literal=a[1].value;o.match=sel[2].value;o.case_sensitive=a[2].checked;}
  if(o.op==="columns")o.columns=d.querySelector("textarea").value.split(/\r?\n/).map(x=>x.trim()).filter(x=>x.length);
  if(o.op==="take")o.limit=Number(a[3].value);
  if(o.op==="join")o.separator=sel[3].value;
  return o;});
 const outputs=[...pg("doc-outputs").children].map(d=>{const s=d.querySelectorAll("select");return {label:d.querySelector("input").value,ref:s[0].value,export:s[1].value};});
 return {profile:"documents",title:pg("doc-title").value,inputs,operations,outputs};
}
pg("numeric-toggle").onclick=pgForm;pg("doc-toggle").onclick=pgDocForm;
pg("doc-add").onclick=()=>{pgInvalidateDoc();pgDocField();};pg("doc-op").onclick=()=>{pgInvalidateDoc();pgDocOp();};pg("doc-output").onclick=()=>{pgInvalidateDoc();pgDocOut();};
pg("doc-manual").onclick=()=>{pgReset();pgDo("manual",{objective:pg("goal").value,form:pgReadDoc()});};
async function pgDownload(id,build){if(busy){pgText("Trwa inne zadanie. Spróbuj ponownie.");return;}busy=true;pgLock(true);try{const r=await fetch("/api/pilot070_program_"+(build?"build":"download"),{method:"POST",headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify(build?{id,confirmation:true}:{id}),credentials:"omit",cache:"no-store"});if(!r.ok||!r.headers.get("Content-Type").startsWith("application/zip")){const x=await r.json();throw Error(x.message||x.error||"Brak wyniku");}const u=URL.createObjectURL(await r.blob()),a=document.createElement("a");a.href=u;a.download=build?"Bob-program-test-build.zip":"Bob-program-source.zip";a.click();setTimeout(()=>URL.revokeObjectURL(u),10000);}catch(e){pgText(e.message)}finally{busy=false;pgLock(false);}}
function pgState(r){pgReady=true;pg("enable").hidden=r.enabled;pg("controls").hidden=!r.enabled;pg("saved").replaceChildren();for(const id of r.saved||[]){for(const build of [false,true]){const b=document.createElement("button");b.textContent=(build?"Zbuduj APK testowy":"Pobierz źródła ZIP")+" · "+id;b.onclick=()=>{if(!build||confirm("Zbudować lokalny APK z podpisem testowym? Nie instaluję."))pgDownload(id,build);};pg("saved").append(b);}}}
async function pgDo(op,data={}){if(busy){pgText("Trwa inne zadanie. Spróbuj ponownie.");return;}busy=true;pgLock(true);try{const r=await api("pilot070_program_"+op,data);if(r.history&&!chatSnapshot068(r))chatRender(r.history);if("enabled" in r){pgState(r);if(op==="status"||op==="enable"||op==="disable")pgText(r.enabled?"Test lokalny włączony.":"Test lokalny wyłączony.");}if(r.status==="clarify"){pgReset();pgText(r.message);pgForm();}if(r.status==="advisory_only"){pgToken=r.token;pgGraph=r.graph_sha;pg("preview").textContent=r.preview;pg("select").hidden=false;pg("discard").hidden=false;pgText("Sprawdź plan. Nie utworzono źródeł.");}if(r.status==="awaiting_approval"){pgToken=r.token;pgSource=r.source_sha;pg("select").hidden=true;pg("keep").hidden=false;pgText("Źródła zweryfikowane w pamięci. Niczego jeszcze nie zapisano.");}if(r.status==="source_ready"||r.status==="discarded"){pgReset();pgText(r.status==="source_ready"?"Źródła zachowane.":"Plan odrzucony.");pgState(await api("pilot070_program_status"));}}catch(e){pgReset();pgText(e.message)}finally{busy=false;pgLock(false);}}
el("pg070").addEventListener("toggle",()=>{if(el("pg070").open){pgReady=false;pgLock(true);pgText("Sprawdzam dostępność…");if(!pg("goal").value)pg("goal").value=chatField059.value;pgDo("status");}});
pg("enable").onclick=()=>pgDo("enable",{confirmation:true});
pg("disable").onclick=()=>{pgReset();pgDo("disable",{confirmation:true});};
pg("prepare").onclick=()=>{pgReset();pgDo("prepare",{objective:pg("goal").value});};
pg("manual").onclick=()=>{pgReset();pgDo("manual",{objective:pg("goal").value,form:pgReadForm()});};
pg("select").onclick=()=>pgDo("select",{token:pgToken,graph_sha:pgGraph,confirmation:true});
pg("keep").onclick=()=>pgDo("keep",{token:pgToken,source_sha:pgSource,confirmation:true});
pg("discard").onclick=()=>pgDo("discard",{token:pgToken,confirmation:true});
'''
