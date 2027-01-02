"""Static markup/script injected within existing nonce-bearing local Bob page."""
HTML='''<details id="pg070"><summary>Tworzenie programu (test lokalny)</summary><button id="pg-enable" disabled>Włącz test</button><p id="pg-status" aria-live="polite"></p><div id="pg-controls" hidden><label>Cel programu<textarea id="pg-goal"></textarea></label><button id="pg-prepare">Zaproponuj plan</button><button id="pg-disable">Wyłącz test</button><button id="pg-numeric-toggle">Program liczbowy</button><button id="pg-doc-toggle">Program do dokumentów</button><button id="pg-collection-toggle">Rejestr wpisów i widoki</button><div id="pg-capabilities" hidden><p>Do propozycji modelu wybierz wszystkie potrzebne rodzaje działań. Nie musisz dodawać każdego kroku.</p><div id="pg-capability-list"></div></div><div id="pg-form" hidden><label>Nazwa programu<input id="pg-title"></label><div id="pg-fields"></div><button id="pg-add">Dodaj pole</button><div id="pg-operations"></div><button id="pg-op">Dodaj działanie</button><button id="pg-manual">Pokaż plan formularza</button></div><div id="pg-doc-form" hidden><label>Nazwa programu dokumentów<input id="pg-doc-title"></label><p>Wybierz rodzaje plików, kolejne działania i wyniki. Pliki otworzysz dopiero w gotowej aplikacji.</p><div id="pg-doc-fields"></div><button id="pg-doc-add">Dodaj dokument</button><div id="pg-doc-ops"></div><button id="pg-doc-op">Dodaj krok dokumentów</button><div id="pg-doc-outputs"></div><button id="pg-doc-output">Dodaj wynik dokumentów</button><button id="pg-doc-manual">Pokaż plan dokumentów</button></div><div id="pg-collection-form" hidden><label>Nazwa programu rejestru<input id="pg-collection-title"></label><p>Dodaj pola wpisu, parametry filtrów, kroki i wyniki. Dane zostają w gotowej aplikacji; bez edycji lub usuwania istniejących wpisów.</p><div id="pg-collection-fields"></div><button id="pg-collection-add">Dodaj pole wpisu</button><div id="pg-collection-computed"></div><button id="pg-collection-compute">Dodaj pole wyliczane</button><button id="pg-collection-remove-computed">Usuń ostatnie pole wyliczane</button><div id="pg-collection-params"></div><button id="pg-collection-param">Dodaj parametr filtra</button><div id="pg-collection-ops"></div><button id="pg-collection-op">Dodaj krok rejestru</button><div id="pg-collection-outputs"></div><button id="pg-collection-output">Dodaj wynik rejestru</button><fieldset id="pg-collection-report"><legend>Opcjonalny raport do PDF</legend><label>Dodaj raport PDF (źródła programu)<input type="checkbox" id="pg-collection-report-enabled" aria-label="Dodaj raport PDF (źródła programu)"></label><div id="pg-collection-report-options" hidden><label>Tytuł raportu PDF<input id="pg-collection-report-title" maxlength="64" aria-label="Tytuł raportu PDF"></label><label>Widok tabeli raportu<select id="pg-collection-report-table" aria-label="Widok tabeli raportu"></select></label><div id="pg-collection-report-summaries"></div><p>Wybierz dokładne wyniki z rejestru. Maksymalnie 200 pozycji / 40 stron A4, tylko ASCII i polskie litery. PDF z gotowej aplikacji wymaga osobnego przygotowania i zapisu. Nie jest to APK ani drukowanie.</p></div><p id="pg-collection-report-status" aria-live="polite"></p></fieldset><button id="pg-collection-manual">Pokaż plan rejestru</button></div><pre id="pg-preview"></pre><p>Niezatwierdzony plan istnieje tylko w tej sesji Boba. Po ponownym uruchomieniu programu przygotuj plan od nowa.</p><button id="pg-revise" type="button" hidden>Popraw ten projekt</button><section id="pg-revision" hidden><label>Co zmienić w tym planie?<textarea id="pg-revision-text" maxlength="1000"></textarea></label><button id="pg-revision-begin" type="button">Pokaż pola do poprawy</button><pre id="pg-revision-root"></pre><div id="pg-revision-fields"></div><button id="pg-revision-review" type="button" hidden>Sprawdź poprawkę</button><pre id="pg-revision-preview" aria-live="polite"></pre><button id="pg-revision-commit" type="button" hidden>Zatwierdź poprawiony plan</button><button id="pg-revision-cancel" type="button">Zrezygnuj z poprawki</button><p id="pg-revision-status" aria-live="polite"></p></section><button id="pg-select" hidden>Przygotuj źródła</button><button id="pg-keep" hidden>Zachowaj źródła</button><button id="pg-discard" hidden>Odrzuć plan</button><div id="pg-saved"></div></div></details>'''
JS=r'''
let pgToken=null,pgGraph=null,pgSource=null,pgReady=false,pgProfile=null;
const pg=(id)=>el("pg-"+id);
function pgText(t){pg("status").textContent=t;}
function pgLock(on){for(const id of ["enable","disable","prepare","manual","select","keep","discard","add","op","numeric-toggle","doc-toggle","doc-add","doc-op","doc-output","doc-manual","collection-toggle","collection-add","collection-compute","collection-remove-computed","collection-param","collection-op","collection-output","collection-manual","revise","revision-begin","revision-review","revision-commit","revision-cancel"])pg(id).disabled=on||!pgReady;}
function pgReset(){pgToken=pgGraph=pgSource=null;for(const x of ["select","keep","discard"])pg(x).hidden=true;pg("preview").textContent="";pgRevisionReset();}
function pgInput(parent,title,type="text"){const l=document.createElement("label"),a=document.createElement("input");l.textContent=title;a.type=type;a.setAttribute("aria-label",title);l.append(a);parent.append(l);return a;}
function pgSelect(parent,label,options){const l=document.createElement("label"),s=document.createElement("select");l.textContent=label;s.setAttribute("aria-label",label);for(const [v,t] of options){const o=document.createElement("option");o.value=v;o.textContent=t;s.append(o);}l.append(s);parent.append(l);return s;}
function pgAdd(){const p=pg("fields"),i=p.children.length+1;if(i>6||pg("operations").children.length)return;const d=document.createElement("fieldset");pgInput(d,"Nazwa pola "+i);pgInput(d,"Minimum pola "+i).value="0";pgInput(d,"Maksimum pola "+i).value="1000";pgInput(d,"Całkowite pole "+i,"checkbox");pgInput(d,"Pokaż pole "+i+" w wynikach","checkbox");p.append(d);}
function pgOp(){const p=pg("operations"),i=p.children.length+1;if(i>12)return;const ds=[...pg("fields").children],ops=[...p.children];const opts=ds.map((d,k)=>["p"+(k+1),d.querySelector("input").value||"Pole "+(k+1)]);ops.forEach((d,k)=>{if(["+","-","*","/"].includes(d.querySelectorAll("select")[1].value))opts.push(["r"+(k+1),d.querySelector("input").value||"Działanie "+(k+1)])});const d=document.createElement("fieldset");pgInput(d,"Nazwa działania "+i);pgSelect(d,"Pierwsze pole działania "+i,opts);pgSelect(d,"Operator działania "+i,[["+","+"],["-","−"],["*","×"],["/","÷"],["gte","≥"],["lte","≤"],["gt",">"],["lt","<"],["eq","="]]);pgSelect(d,"Drugie pole działania "+i,opts);pgInput(d,"Tekst jeśli prawda "+i);pgInput(d,"Tekst jeśli fałsz "+i);pgInput(d,"Pokaż działanie "+i+" w wynikach","checkbox").checked=true;p.append(d);}
pg("add").onclick=pgAdd;pg("op").onclick=pgOp;
function pgForm(){pgProfile=null;pgCapabilities(null);pgInvalidateDoc();pg("collection-form").hidden=true;pg("doc-form").hidden=true;pg("form").hidden=false;if(!pg("fields").children.length){pgAdd();pgAdd();}}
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
function pgInvalidateDoc(){if(!pgToken)return;pgGraph=pgSource=null;pgRevisionReset();pg("select").hidden=true;pg("keep").hidden=true;pg("preview").textContent="Formularz zmieniony. Pokaż i sprawdź nowy plan przed utworzeniem źródeł.";pgText("Poprzedni plan nie odpowiada bieżącym polom.");}
function pgDocForm(){pgProfile="documents";pgCapabilities("documents");pgInvalidateDoc();pg("collection-form").hidden=true;pg("form").hidden=true;pg("doc-form").hidden=false;if(!pg("doc-fields").children.length)pgDocField();}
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

const pgCapabilityLabels={documents:[["lines","Podział tekstu na wiersze"],["filter_lines","Filtr wierszy tekstu"],["where","Filtr tabeli"],["columns","Wybór kolumn"],["take","Ograniczenie liczby pozycji"],["count","Liczenie pozycji"],["join","Łączenie tekstu"]],collection:[["where","Filtrowanie"],["sort","Sortowanie"],["columns","Wybór kolumn"],["take","Ograniczenie liczby pozycji"],["count","Liczenie pozycji"],["sum","Sumowanie"]]};
let pgCapabilityProfile=null;
function pgCapabilities(profile){
 pg("capabilities").hidden=!profile;if(pgCapabilityProfile===profile)return;pgCapabilityProfile=profile;
 const p=pg("capability-list");p.replaceChildren();if(!profile)return;
 for(const [id,title] of pgCapabilityLabels[profile]){const x=pgInput(p,title,"checkbox");x.value=id;x.addEventListener("change",pgInvalidateDoc);}
}
function pgChosenCapabilities(){return [...pg("capability-list").querySelectorAll("input[type=checkbox]")].filter(x=>x.checked).map(x=>x.value);}
function pgCollectionTyped(isParam){
 const root=pg(isParam?"collection-params":"collection-fields"),i=root.children.length+1;if(i>(isParam?6:8)||(!isParam&&pg("collection-computed").children.length)||pg("collection-ops").children.length||pg("collection-outputs").children.length)return;
 const d=document.createElement("fieldset"),name=(isParam?"parametru filtra ":"pola wpisu ")+i;
 pgInput(d,"Nazwa "+name);pgSelect(d,"Typ "+name,[["tekst","Tekst"],["liczba","Liczba"],["data","Data"]]);root.append(d);
}
function pgCollectionRefs(){return [["records","Zapisane wpisy"],...[...pg("collection-ops").children].map((d,k)=>["r"+(k+1),"Krok "+(k+1)])];}
function pgCollectionFieldOpts(isParam){const base=[...pg(isParam?"collection-params":"collection-fields").children].map((d,k)=>[(isParam?"p":"f")+(k+1),d.querySelector("input").value||((isParam?"Parametr ":"Pole ")+(k+1))]);if(!isParam)[...pg("collection-computed").children].forEach((d,k)=>base.push(["c"+(k+1),d.querySelector("input").value||"Pole wyliczane "+(k+1)]));return base;}
function pgCollectionComputed(){
 const root=pg("collection-computed"),i=root.children.length+1;if(i>4||pg("collection-fields").children.length+i>8||pg("collection-ops").children.length||pg("collection-outputs").children.length)return;
 const numeric=[...pg("collection-fields").children].flatMap((d,k)=>d.querySelector("select").value==="liczba"?[["field:f"+(k+1),d.querySelector("input").value||"Pole "+(k+1)]]:[]);
 [...root.children].forEach((d,k)=>numeric.push(["field:c"+(k+1),d.querySelector("input").value||"Pole wyliczane "+(k+1)]));if(!numeric.length){pgText("Najpierw dodaj pole liczbowe wpisu.");return;}
 const d=document.createElement("fieldset");pgInput(d,"Nazwa pola wyliczanego "+i);const choice=pgSelect(d,"Element wzoru "+i,[...numeric,["literal:","Liczba stała"],["operator:+","+"],["operator:-","−"],["operator:*","×"],["operator:/","÷"],["brace:(","("],["brace:)",")"]]);
 const literal=pgInput(d,"Liczba stała wzoru "+i),view=document.createElement("p");literal.inputMode="decimal";d.append(view);d.tokens=[];
 const update=()=>{literal.parentElement.hidden=choice.value!=="literal:";view.textContent=d.tokens.map(t=>t.kind==="field"?(pgCollectionFieldOpts(false).find(x=>x[0]===t.value)||[null,"Brak pola"])[1]:t.value).join(" ");};choice.onchange=update;
 const add=document.createElement("button");add.type="button";add.textContent="Dodaj element wzoru "+i;add.onclick=()=>{if(d.tokens.length>=31)return;const [kind,value]=choice.value.split(":",2);d.tokens.push({kind,value:kind==="literal"?literal.value:value});update();pgInvalidateDoc();};d.append(add);
 const remove=document.createElement("button");remove.type="button";remove.textContent="Usuń ostatni element wzoru "+i;remove.onclick=()=>{d.tokens.pop();update();pgInvalidateDoc();};d.append(remove);root.append(d);d.refreshComputed=update;update();
}

function pgCollectionOp(){
 const root=pg("collection-ops"),i=root.children.length+1;if(i>12||pg("collection-outputs").children.length)return;
 const fields=pgCollectionFieldOpts(false),params=pgCollectionFieldOpts(true);if(!fields.length)return;
 const d=document.createElement("fieldset"),op=pgSelect(d,"Działanie rejestru "+i,[["where","Filtruj"],["sort","Sortuj"],["columns","Wybierz kolumny"],["take","Pierwsze pozycje"],["count","Policz pozycje"],["sum","Suma"]]);
 pgSelect(d,"Źródło kroku rejestru "+i,pgCollectionRefs());
 const field=pgSelect(d,"Pole działania rejestru "+i,fields),param=pgSelect(d,"Parametr działania rejestru "+i,params),rel=pgSelect(d,"Porównanie rejestru "+i,[["eq","Równa się"],["contains","Zawiera"],["gt",">"],["gte","≥"],["lt","<"],["lte","≤"]]);
 const dir=pgSelect(d,"Kierunek sortowania "+i,[["asc","Rosnąco"],["desc","Malejąco"]]);
 const checks=document.createElement("fieldset");for(const [id,label] of fields){const x=pgInput(checks,"Pokaż kolumnę "+label+" w kroku "+i,"checkbox");x.value=id;}d.append(checks);
 const limit=pgInput(d,"Maksymalna liczba wpisów "+i,"number");limit.value="10";limit.min="1";limit.max="1000";
 const update=()=>{for(const [x,allowed] of [[field,["where","sort","sum"]],[param,["where"]],[rel,["where"]],[dir,["sort"]],[limit,["take"]]])x.parentElement.hidden=!allowed.includes(op.value);checks.hidden=op.value!=="columns";};op.onchange=update;update();root.append(d);
}
function pgCollectionOut(){
 const root=pg("collection-outputs"),i=root.children.length+1;if(i>6)return;const d=document.createElement("fieldset");pgInput(d,"Nazwa wyniku rejestru "+i);pgSelect(d,"Źródło wyniku rejestru "+i,pgCollectionRefs());pgSelect(d,"Zapis wyniku rejestru "+i,[["none","Tylko podgląd"],["txt","Nowy plik TXT"],["csv","Nowy plik CSV"]]);root.append(d);
}

// Optional report choices are derived only from currently declared outputs.
// A dependency edit clears all prior choices, never silently reassigns a ref.
function pgReportRefresh(){
 const enabled=pg("collection-report-enabled"),options=pg("collection-report-options"),title=pg("collection-report-title"),select=pg("collection-report-table"),summary=pg("collection-report-summaries"),note=pg("collection-report-status");
 options.hidden=!enabled.checked;select.replaceChildren();summary.replaceChildren();
 const empty=document.createElement("option");empty.value="";empty.textContent="Wybierz widok tabeli";select.append(empty);select.value="";
 const computed=pg("collection-computed").children.length>0;
 title.disabled=select.disabled=computed;
 if(computed){note.textContent=enabled.checked?"Raport PDF nie obsługuje jeszcze pól wyliczanych. Wyłącz raport lub usuń wyliczenie.":"";return;}
 const types=new Map([["records","table"]]);
 [...pg("collection-ops").children].forEach((d,k)=>{const s=d.querySelectorAll("select"),op=s[0].value,input=s[1].value;if(types.get(input)==="table"&&["where","sort","columns","take","sum","count"].includes(op))types.set("r"+(k+1),["sum","count"].includes(op)?"scalar":"table");});
 const rows=[...pg("collection-outputs").children].map(d=>{const s=d.querySelectorAll("select");return {label:d.querySelector("input").value.trim(),ref:s[0].value,export:s[1].value};});
 const unique=rows.filter(v=>v.label&&rows.filter(x=>x.ref===v.ref).length===1&&rows.filter(x=>x.label.toLocaleLowerCase()===v.label.toLocaleLowerCase()).length===1&&((types.get(v.ref)==="table"&&["none","csv"].includes(v.export))||(types.get(v.ref)==="scalar"&&["none","txt"].includes(v.export))));
 for(const v of unique){if(types.get(v.ref)==="table"){const o=document.createElement("option");o.value=v.ref;o.textContent=v.label;select.append(o);}else{const x=pgInput(summary,"Podsumowanie: "+v.label,"checkbox");x.value=v.ref;}}
 note.textContent=enabled.checked?"Wybierz widok i ewentualne podsumowania od nowa po zmianie kroków.":"";
}
function pgReportSelection(){return {version:1,title:pg("collection-report-title").value,table_ref:pg("collection-report-table").value,summary_refs:[...pg("collection-report-summaries").querySelectorAll("input[type=checkbox]")].filter(x=>x.checked).map(x=>x.value)};}

function pgReadCollection(){
 const typed=(id)=>[...pg(id).children].map(d=>({label:d.querySelector("input").value,type:d.querySelector("select").value}));
 const operations=[...pg("collection-ops").children].map(d=>{const s=d.querySelectorAll("select"),o={op:s[0].value,input:s[1].value};if(["where","sort","sum"].includes(o.op))o.field=s[2].value;if(o.op==="where"){o.parameter=s[3].value;o.relation=s[4].value;}if(o.op==="sort")o.direction=s[5].value;if(o.op==="columns")o.fields=[...d.querySelectorAll("input[type=checkbox]")].filter(x=>x.checked).map(x=>x.value);if(o.op==="take")o.limit=Number(d.querySelector("input[type=number]").value);return o;});
 const outputs=[...pg("collection-outputs").children].map(d=>{const s=d.querySelectorAll("select");return {label:d.querySelector("input").value,ref:s[0].value,export:s[1].value};});
 const form={profile:"collection",title:pg("collection-title").value,fields:typed("collection-fields"),parameters:typed("collection-params"),operations,outputs};if(pg("collection-computed").children.length)form.computed=[...pg("collection-computed").children].map(d=>({label:d.querySelector("input").value,tokens:d.tokens.map(t=>({...t}))}));if(pg("collection-report-enabled").checked)form.report=pgReportSelection();return form;
}
function pgCollectionForm(){pgProfile="collection";pgCapabilities("collection");pgInvalidateDoc();pg("form").hidden=true;pg("doc-form").hidden=true;pg("collection-form").hidden=false;if(!pg("collection-fields").children.length)pgCollectionTyped(false);pgReportRefresh();}
function pgCollectionChanged(event){for(const d of pg("collection-computed").children)if(d.refreshComputed)d.refreshComputed();if(!event||!event.target||!pg("collection-report").contains(event.target)||event.target===pg("collection-report-enabled"))pgReportRefresh();pgInvalidateDoc();}
pg("collection-form").addEventListener("input",pgCollectionChanged);pg("collection-form").addEventListener("change",pgCollectionChanged);
pg("collection-toggle").onclick=pgCollectionForm;
pg("collection-add").onclick=()=>{pgInvalidateDoc();pgCollectionTyped(false);pgReportRefresh();};
pg("collection-compute").onclick=()=>{pgInvalidateDoc();pgCollectionComputed();pgReportRefresh();};
pg("collection-remove-computed").onclick=()=>{const r=pg("collection-computed");if(r.lastElementChild&&!pg("collection-ops").children.length&&!pg("collection-outputs").children.length){r.lastElementChild.remove();pgInvalidateDoc();pgReportRefresh();}};
pg("collection-param").onclick=()=>{pgInvalidateDoc();pgCollectionTyped(true);pgReportRefresh();};
pg("collection-op").onclick=()=>{pgInvalidateDoc();pgCollectionOp();pgReportRefresh();};
pg("collection-output").onclick=()=>{pgInvalidateDoc();pgCollectionOut();pgReportRefresh();};
pg("collection-manual").onclick=()=>{pgReset();pgDo("manual",{objective:pg("goal").value,form:pgReadCollection()});};
pg("goal").addEventListener("input",pgInvalidateDoc);
async function pgDownload(id,build){if(busy){pgText("Trwa inne zadanie. Spróbuj ponownie.");return;}busy=true;pgLock(true);try{const r=await fetch("/api/pilot070_program_"+(build?"build":"download"),{method:"POST",headers:{"Content-Type":"application/json","X-Agent-Token":token},body:JSON.stringify(build?{id,confirmation:true}:{id}),credentials:"omit",cache:"no-store"});if(!r.ok||!r.headers.get("Content-Type").startsWith("application/zip")){const x=await r.json();throw Error(x.message||x.error||"Brak wyniku");}const u=URL.createObjectURL(await r.blob()),a=document.createElement("a");a.href=u;a.download=build?"Bob-program-test-build.zip":"Bob-program-source.zip";a.click();setTimeout(()=>URL.revokeObjectURL(u),10000);}catch(e){pgText(e.message)}finally{busy=false;pgLock(false);}}
function pgState(r){pgReady=true;pg("enable").hidden=r.enabled;pg("controls").hidden=!r.enabled;pg("saved").replaceChildren();for(const id of r.saved||[]){for(const build of ((r.source_only||[]).includes(id)?[false]:[false,true])){const b=document.createElement("button");b.textContent=(build?"Zbuduj APK testowy":"Pobierz źródła ZIP")+" · "+id;b.onclick=()=>{if(!build||confirm("Zbudować lokalny APK z podpisem testowym? Nie instaluję."))pgDownload(id,build);};pg("saved").append(b);}}}
async function pgDo(op,data={}){if(busy){pgText("Trwa inne zadanie. Spróbuj ponownie.");return;}const reportInputs=op==="manual"&&data.form&&data.form.report?[...pg("collection-form").querySelectorAll("input,textarea,select"),pg("goal")].map(x=>[x,x.disabled]):[];busy=true;pgLock(true);for(const [x] of reportInputs)x.disabled=true;try{const r=await api("pilot070_program_"+op,data);if(r.history&&!chatSnapshot068(r))chatRender(r.history);if("enabled" in r){pgState(r);if(op==="status"||op==="enable"||op==="disable")pgText(r.enabled?"Test lokalny włączony.":"Test lokalny wyłączony.");}if(r.status==="clarify"){pgReset();pgText(r.message);if(r.profile==="documents")pgDocForm();else if(r.profile==="collection")pgCollectionForm();else pgForm();}if(r.status==="advisory_only"){pgToken=r.token;pgGraph=r.graph_sha;pg("preview").textContent=r.preview;pg("select").hidden=false;pg("revise").hidden=false;pg("discard").hidden=false;pgText("Sprawdź plan. Nie utworzono źródeł.");}if(r.status==="awaiting_approval"){pgToken=r.token;pgSource=r.source_sha;pg("select").hidden=true;pgRevisionReset();pg("keep").hidden=false;pgText("Źródła zweryfikowane w pamięci. Niczego jeszcze nie zapisano.");}if(r.status==="source_ready"||r.status==="discarded"){pgReset();pgText(r.status==="source_ready"?"Źródła zachowane.":"Plan odrzucony.");pgState(await api("pilot070_program_status"));}}catch(e){pgReset();pgText(e.message)}finally{for(const [x,was] of reportInputs)x.disabled=was;busy=false;pgLock(false);}}
el("pg070").addEventListener("toggle",()=>{if(el("pg070").open){pgReady=false;pgLock(true);pgText("Sprawdzam dostępność…");if(!pg("goal").value)pg("goal").value=chatField059.value;pgDo("status");}});
pg("enable").onclick=()=>pgDo("enable",{confirmation:true});
pg("disable").onclick=()=>{pgReset();pgDo("disable",{confirmation:true});};
pg("prepare").onclick=()=>{const ops=pgChosenCapabilities();if(pgProfile&&!ops.length){pgText("Wybierz potrzebne rodzaje działań lub uzupełnij formularz.");return;}pgReset();pgDo("prepare",pgProfile?{objective:pg("goal").value,profile:pgProfile,operations:ops}:{objective:pg("goal").value});};
pg("manual").onclick=()=>{pgReset();pgDo("manual",{objective:pg("goal").value,form:pgReadForm()});};
pg("select").onclick=()=>pgDo("select",{token:pgToken,graph_sha:pgGraph,confirmation:true});
pg("keep").onclick=()=>pgDo("keep",{token:pgToken,source_sha:pgSource,confirmation:true});
pg("discard").onclick=()=>pgDo("discard",{token:pgToken,confirmation:true});
let pgRevision=null,pgRevisionVersion=0;
const pgRev=id=>pg("revision-"+id);
function pgRevisionReset(){
 pgRevisionVersion++;pgRevision=null;pg("revise").hidden=true;
 pg("revision").hidden=true;pgRev("text").value="";pgRev("root").textContent="";
 pgRev("fields").replaceChildren();pgRev("preview").textContent="";pgRev("status").textContent="";
 pgRev("review").hidden=true;pgRev("commit").hidden=true;
}
function pgRevisionReviewInvalid(){
 if(!pgRevision)return;pgRevisionVersion++;pgRevision.review=null;pgRev("commit").hidden=true;
 pgRev("preview").textContent="";pgRev("status").textContent="Sprawdź aktualne wartości przed zatwierdzeniem.";
}
function pgRevisionInfo(){
 return {program_token:pgToken,graph_sha:pgGraph,epoch:chatEpoch068};
}
function pgRevisionFields(fields){
 const list=pgRev("fields");list.replaceChildren();
 const labels={title:"Tytuł",label:"Nazwa",min:"Minimum",max:"Maksimum",integer:"Liczby całkowite",literal:"Szukany tekst",match:"Dopasowanie",case_sensitive:"Wielkość liter",limit:"Liczba pozycji",direction:"Kolejność",relation:"Porównanie",yes:"Tekst gdy prawda",no:"Tekst gdy fałsz"};
 for(const f of fields){
  const row=document.createElement("fieldset"),l=document.createElement("label"),a=document.createElement("input"),p=f.path;
  const section=p[0]==="nodes"?"Element "+(p[1]+1):p[0]==="fields"?"Pole "+(p[1]+1):p[0]==="parameters"?"Parametr "+(p[1]+1):p[0]==="outputs"?"Wynik "+(p[1]+1):p[0]==="computed"?"Wyliczenie "+(p[1]+1):"";
  l.textContent=(f.caption?f.caption+" · ":section?section+" · ":"")+(labels[p[p.length-1]]||"Wartość");
  a.type=typeof f.current==="boolean"?"checkbox":typeof f.current==="number"?"number":"text";
  if(a.type==="checkbox")a.checked=f.current;else a.value=String(f.current);
  a.addEventListener("input",pgRevisionReviewInvalid);a.addEventListener("change",pgRevisionReviewInvalid);
  l.append(a);row.append(l);row.revisionField=f;row.revisionInput=a;list.append(row);
 }
}
function pgRevisionEdits(){
 return [...pgRev("fields").children].flatMap(row=>{
  const f=row.revisionField,a=row.revisionInput;let value;
  if(typeof f.current==="boolean")value=a.checked;
  else if(typeof f.current==="number"){if(!/^-?[0-9]+$/.test(a.value))throw Error("Wpisz pełną liczbę.");value=Number(a.value);if(!Number.isSafeInteger(value))throw Error("Liczba spoza zakresu.");}
  else value=a.value;
  return value===f.current?[]:[{field:f.id,old:f.current,new:value}];
 });
}
async function pgRevWork(op,body,done){
 if(busy||!pgToken||!pgGraph)return;
 const owner=pgToken,graph=pgGraph,version=pgRevisionVersion;
 const inputStates=[...el("pg070").querySelectorAll("input,textarea,select"),el("turn-ceiling071")].map(x=>[x,x.disabled]);
 busy=true;pgLock(true);for(const [x] of inputStates)x.disabled=true;
 try{
  const result=await api("pilot076_revision_"+op,{...pgRevisionInfo(),...body});
  if(owner!==pgToken||graph!==pgGraph||version!==pgRevisionVersion)return;
  done(result);
 }catch(e){if(version===pgRevisionVersion){pgRev("status").textContent=e.message;pgRev("commit").hidden=true;}}
 finally{for(const [x,was] of inputStates)x.disabled=was;busy=false;pgLock(false);}
}
pg("revise").onclick=()=>{
 if(busy||!pgToken||!pgGraph)return;
 pg("revision").hidden=false;pg("revise").hidden=true;pg("select").hidden=true;
 pgRev("text").focus();
};
function pgRevisionDraftChanged(){
 if(pgRevision){pgRevisionReviewInvalid();pgRevision=null;pgRev("fields").replaceChildren();pgRev("root").textContent="";pgRev("review").hidden=true;}
}
pgRev("text").addEventListener("input",pgRevisionDraftChanged);
pgRev("begin").onclick=()=>{
 const correction=pgRev("text").value.trim(),mode=el("turn-ceiling071").value;
 if(!correction){pgRev("status").textContent="Podaj, co chcesz zmienić.";return;}
 pgRevisionReviewInvalid();pgRevision=null;pgRev("fields").replaceChildren();pgRev("review").hidden=true;
 pgRevWork("begin",{correction,mode,confirmation:true},r=>{
  if(r.status!=="choose_fields"){pgRev("status").textContent=r.message;return;}
  pgRevision={token:r.token,correction,mode,review:null};pgRev("root").textContent=[r.original_goal,...r.prior_corrections,r.current_preview].join("\n");
  pgRevisionFields(r.fields);pgRev("review").hidden=false;pgRev("status").textContent="Uzupełnij tylko zmienione pola. Niczego jeszcze nie zmieniono.";
 });
};
pgRev("review").onclick=()=>{
 if(!pgRevision)return;
 let edits;try{edits=pgRevisionEdits()}catch(e){pgRev("status").textContent=e.message;return;}
 const p=pgRevision;pgRevisionReviewInvalid();
 pgRevWork("review",{revision_token:p.token,correction:p.correction,mode:p.mode,edits},r=>{
  if(r.status!=="review"){pgRev("status").textContent=r.message;return;}
  p.review=r.review_sha;pgRev("preview").textContent=r.diff.map(x=>String(x.old)+" → "+String(x.new)).join("\n")+"\n\n"+r.preview;
  pgRev("commit").hidden=false;pgRev("status").textContent="Sprawdź cały zmieniony plan. Nie utworzono źródeł.";
 });
};
pgRev("commit").onclick=()=>{
 if(!pgRevision||!pgRevision.review)return;
 if(el("turn-ceiling071").value!==pgRevision.mode){pgRevisionReviewInvalid();return;}
 let edits;try{edits=pgRevisionEdits()}catch(e){pgRev("status").textContent=e.message;return;}
 const p=pgRevision;
 pgRevWork("commit",{revision_token:p.token,correction:p.correction,mode:p.mode,edits,review_sha:p.review,confirmation:true},r=>{
  if(r.status!=="advisory_only")return;
  if(r.history&&!chatSnapshot068(r))chatRender(r.history);
  pgRevisionReset();pgToken=r.token;pgGraph=r.graph_sha;pgSource=null;pg("preview").textContent=r.preview;
  pg("revise").hidden=false;pg("select").hidden=false;pg("discard").hidden=false;pgText("Poprawiony plan. Przygotowanie źródeł nadal wymaga osobnego wyboru.");
 });
};
pgRev("cancel").onclick=()=>{
 if(busy)return;
 const finish=()=>{pgRevisionReset();if(pgToken&&pgGraph){pg("revise").hidden=false;pg("select").hidden=false;}};
 if(!pgRevision){finish();return;}
 pgRevWork("cancel",{revision_token:pgRevision.token,confirmation:true},finish);
};
el("turn-ceiling071").addEventListener("change",pgRevisionDraftChanged);

'''
