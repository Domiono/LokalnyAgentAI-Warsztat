/* HOLD optional DOM component. No endpoints, no production mounting.
 * bridge is trusted session-bound host adapter; every action invalidates
 * host view, serializes with project changes, and checks server-side consent.
 */
function experiencePanel070(root,bridge,enabled=false){
 if(enabled!==true)return null;
 let generation=0, busy=false,closed=false;
 const line=(text)=>{const p=root.ownerDocument.createElement("p");p.textContent=text;root.appendChild(p);};
 const button=(text,action)=>{const b=root.ownerDocument.createElement("button");b.type="button";b.textContent=text;b.addEventListener("click",()=>{if(!closed&&!busy)action();});root.appendChild(b);};
 function render(m){
  root.replaceChildren();line("Zapamiętane sprawdzone metody · tylko ten projekt");
  if(!m||m.state!=="ready"||!Array.isArray(m.rows)){line("Pamięć metod niedostępna. Nie usunięto żadnych wpisów.");button("Sprawdź ponownie",refresh);return;}
  if(!m.rows.every(r=>typeof r.id==="string"&&/^[0-9a-f]{64}$/.test(r.id)&&["active","expired","revoked","clock"].includes(r.status)&&Number.isSafeInteger(r.expires)&&Number.isFinite(new Date(r.expires*1000).getTime()))){line("Nie można odczytać pamięci metod.");return;}
  if(!m.rows.length)line("Brak zapisanych metod w tym projekcie.");
  for(const r of m.rows){
   const id=r.id,short=id.slice(0,12),when=new Date(r.expires*1000).toLocaleString("pl-PL");
   line("Metoda "+short+" · "+({active:"Aktywna",expired:"Wygasła",revoked:"Wyłączona",clock:"Nieprawidłowy zegar"})[r.status]+" · do "+when);
   if(r.status!=="revoked")button("Wyłącz metodę "+short,()=>manage(id,"revoke"));
   button("Usuń metodę "+short,()=>manage(id,"delete"));
  }
  button("Odśwież",refresh);
 }
 async function refresh(){if(closed||busy)return;const g=++generation;busy=true;let m;
  try{m=await bridge.list();}catch(_){m=null;}
  if(closed||g!==generation)return;busy=false;render(m);
 }
 async function manage(id,action){
  const g=generation;
  if(!root.ownerDocument.defaultView.confirm((action==="delete"?"Usunąć":"Wyłączyć")+" tę zapamiętaną metodę w bieżącym projekcie? Pliki i rozmowy pozostaną bez zmian."))return;
  if(closed||busy||g!==generation)return;busy=true;
  let ok=false;try{ok=(await bridge.manage(id,action))===true;}catch(_){}
  if(closed||g!==generation)return;busy=false;
  root.ownerDocument.defaultView.alert(ok?"Zmieniono pamięć metod.":"Nie zmieniono pamięci. Sprawdź aktualny projekt.");await refresh();
 }
 async function offer(m){
  if(closed||busy||!m||m.state!=="confirm"||!Number.isSafeInteger(m.reads)||!Number.isSafeInteger(m.checks)||m.retention_days!==30)return;
  const g=++generation;busy=true;
  let ok=false;
  try{
   if(root.ownerDocument.defaultView.confirm("Zapamiętać tę sprawdzoną metodę? Odczyty: "+m.reads+", sprawdzenia: "+m.checks+". Przez 30 dni Bob może proponować ponowne użycie w tym projekcie. Nie zapisuje wyników ani nazw plików i nie uruchamia zadań sam."))ok=typeof(await bridge.learn())==="string";
   else await bridge.discardOffer();
  }catch(_){}
  if(closed||g!==generation)return;busy=false;
  root.ownerDocument.defaultView.alert(ok?"Zapamiętano metodę.":"Nie zapamiętano metody.");await refresh();
 }
 function close(){closed=true;generation++;bridge.close();root.replaceChildren();}
 refresh();
 return Object.freeze({offer,close,refresh});
}
