HTML=r'''<details id="restore079-panel"><summary>Przywróć lokalną kopię ZIP (nowy katalog)</summary>
<p>Mała lokalna kopia 1–6 plików, do 4 MiB. Wybierz ZIP i wpisz istniejący lokalny katalog nadrzędny oraz nazwę nowego folderu. Bob nie nadpisze istniejącego folderu, nie otworzy projektu, nie uruchomi plików i nie odtworzy rozmów, ustawień ani kluczy.</p>
<label for="restore079-file">Lokalna kopia ZIP</label><input id="restore079-file" type="file" accept=".zip,application/zip"/>
<label for="restore079-parent">Istniejący lokalny katalog nadrzędny (pełna ścieżka)</label><input id="restore079-parent" maxlength="220" autocomplete="off"/>
<label for="restore079-folder">Nazwa nowego folderu</label><input id="restore079-folder" maxlength="100" autocomplete="off"/>
<button id="restore079-review" type="button">Sprawdź zakres przywrócenia</button>
<pre id="restore079-inventory"></pre><button id="restore079-commit" hidden type="button">Utwórz nowy folder i przywróć pliki</button>
<button id="restore079-discard" hidden type="button" class="secondary">Anuluj przywrócenie</button><p id="restore079-status" aria-live="polite"></p></details>'''
JS=r'''
(function(){
 const d=k=>el("restore079-"+k);let cap=null,selection=null,running=false;
 function draw(r){
  cap=r.token?r:null;d("status").textContent=r.notice||"Nie potwierdzono operacji.";
  d("inventory").textContent=r.entries?([r.destination,"SHA-256 ZIP: "+r.archive_sha256,...r.entries.map(x=>x.path+" | "+x.size+" B | CRC32 "+x.crc32+" | SHA-256 "+x.sha256)]).join("\n"):"";
  d("commit").hidden=r.phase!=="review";d("discard").hidden=!cap;
 }
 function current(){return [d("file").files?.[0],d("parent").value,d("folder").value];}
 function unchanged(){const n=current();return selection&&n.every((x,i)=>x===selection[i]);}
 async function work(fn){
  if(busy||running)return;busy=true;running=true;
  const keys=["file","parent","folder","review","commit","discard"];keys.forEach(k=>d(k).disabled=true);el("chat-send").disabled=true;
  try{draw(await fn());}catch(e){selection=null;draw({phase:"idle",notice:String(e.message||"Nie potwierdzono operacji.")});}
  finally{running=false;busy=false;keys.forEach(k=>d(k).disabled=false);el("chat-send").disabled=false;}
 }
 async function invalidate(){
  if(!cap)return;const old=cap;selection=null;draw({phase:"idle",notice:"Wybór zmienił się. Sprawdź od nowa."});
  try{await api("restore079_discard",{token:old.token});}catch(e){}
 }
 for(const k of ["file","parent","folder"])d(k).addEventListener("change",invalidate);
 d("review").onclick=()=>work(async()=>{
   selection=current();const [f,parent,folder]=selection;
   if(!f||f.size<22||f.size>4259840||!crypto.subtle)throw Error("Wybierz mały lokalny ZIP.");
   const offer=await api("restore079_offer",{name:f.name,size:f.size,parent,folder,confirmation:true});
   const raw=await f.arrayBuffer();if(!unchanged()||raw.byteLength!==offer.size)throw Error("Wybór zmienił się.");
   const sha=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",raw)),b=>b.toString(16).padStart(2,"0")).join("");
   if(!unchanged()||!token||expired059)throw Error("Wybór zmienił się.");
   const res=await fetch("/api/restore079_attach_bytes",{method:"POST",headers:{"Content-Type":"application/octet-stream","X-Agent-Token":token,"X-Bob-Restore-Token":offer.token,"X-Bob-Restore-SHA256":sha},body:raw,credentials:"omit",cache:"no-store"});
   if(res.status===403)throw sessionLost059();const r=await res.json();if(!res.ok)throw Error(r.error||"Nie potwierdzono ZIP.");
   if(r.archive_sha256!==sha||!unchanged())throw Error("Nie potwierdzono zgodności bajtów.");
   return r;
 });
 d("commit").onclick=()=>work(async()=>{
   if(!cap||cap.phase!=="review"||!unchanged())throw Error("Wybór zmienił się. Sprawdź od nowa.");
   const r=await api("restore079_commit",{token:cap.token,review_sha:cap.review_sha,confirmation:true});
   selection=null;d("file").value="";return r;
 });
 d("discard").onclick=()=>work(async()=>{if(!cap)throw Error("Brak zakresu.");const r=await api("restore079_discard",{token:cap.token});selection=null;d("file").value="";return r;});
})();
'''
