"""Generate disposable telemetry-only variant; never edit audited source in-place."""
from pathlib import Path
import hashlib,json,base64,re
P=Path(__file__).parent; B=P.parent; out=P/'generated';out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={
 'geometry-mobile/scratch/geometry-worker.mjs':'574fe93d0a2fb275f7416ef7c784f76e62418f50b679449f15ce9549fd60553d',
 'geometry-mobile/private_shell070.js':'0375d925a0c87c96b064b066b779f9c2cf9d97c3dc6094f9fc0098fab6403364',
 'geometry-mobile/OfflineGeometryHost070.java':'a8e94d4d3683a740713717aea500b5288687a26090b3654955b81235537e526d',
 'geometry-native/GeometrySmoke070.java':'3512dc768f4bd3a8cc76c56456551f43f391242721678fcca40cac152f5cb2e9',
 'geometry-native/run-native.sh':'f528ed2084a8dc5ca238a556196265a47ce78f30d816f975afd386999caddbe0'}
def get(n):
 b=(B/n).read_bytes();assert sha(b)==pins[n],n;return b.decode()
def rep(s,a,b):
 assert s.count(a)==1,a;return s.replace(a,b)
w=get('geometry-mobile/scratch/geometry-worker.mjs')
# No raw source, nonce, URL, stack or exception text in telemetry.
w=rep(w,'let busy=false;','''let busy=false,currentId="",stage="scope";
const diag=(code)=>self.postMessage({kind:"diag",id:currentId,code});
const exceptionClass=e=>["Error","TypeError","SecurityError","NetworkError","CompileError","LinkError","RuntimeError","DOMException","RangeError"].includes(e?.name)?e.name:"Other";
''')
w=rep(w,' const wasmSha=await binaryHash(wasm);',' stage="wasm_hash";const wasmSha=await binaryHash(wasm);')
w=rep(w,' ensure(await binaryHash(source)===sourceSha,"source digest");',' stage="source_hash";ensure(await binaryHash(source)===sourceSha,"source digest");diag("source_hash_ok");stage="schema";')
w=rep(w,'const mod=await Module({wasmBinary:wasm});mod.setup();','stage="wasm_init";diag("wasm_init");const mod=await Module({wasmBinary:wasm});mod.setup();diag("wasm_ready");stage="geometry";')
w=rep(w,'  const source=new TextEncoder().encode(d.source);','  currentId=d.id;diag("worker_scope_ok");const source=new TextEncoder().encode(d.source);')
w=rep(w,'  self.postMessage({kind:"result",id:d.id','  stage="receipt";diag("receipt_ready");self.postMessage({kind:"result",id:d.id')
w=rep(w,' }catch(_){self.postMessage({kind:"held",id:',' }catch(e){if(currentId)diag("worker_fail_"+stage+"_"+exceptionClass(e));self.postMessage({kind:"held",id:')
(out/'geometry-worker.mjs').write_text(w);worker_sha=sha(w.encode())
s=get('geometry-mobile/private_shell070.js')
s=rep(s,' function need(x){if(!x)throw Error("held")}',''' let stage="init",events=0;
 function diag(x){if(events++<80&&/^[a-zA-Z0-9_]{1,90}$/.test(x))console.info("BOBGEOM070_"+x)}
 const exceptionClass=e=>["Error","TypeError","SecurityError","NetworkError","CompileError","LinkError","RuntimeError","DOMException","RangeError"].includes(e?.name)?e.name:"Other";
 function need(x){if(!x)throw Error("held")}''')
s=rep(s,' function held(){if(!closed',' function held(){diag("shell_hold_"+stage);if(!closed')
s=rep(s,'  const raw=Uint8Array','  stage="worker_hash";diag("worker_chunks_complete");const raw=Uint8Array')
s=rep(s,'  url=URL.createObjectURL','  diag("worker_hash_ok");stage="worker_construct";url=URL.createObjectURL')
s=rep(s,'  timer=setTimeout(held,8000);worker.onerror=held;','  diag("worker_constructed");stage="worker_wait";timer=setTimeout(()=>{diag("worker_timeout");held()},8000);worker.onerror=()=>{diag("worker_error_event");held()};')
s=rep(s,'   const d=e.data;need(d.kind==="result"','''   const d=e.data;
   if(d?.kind==="diag"){need(d.id===init.id&&Object.keys(d).sort().join(",")==="code,id,kind"&&/^(worker_scope_ok|source_hash_ok|wasm_init|wasm_ready|receipt_ready|worker_fail_(scope|wasm_hash|source_hash|schema|wasm_init|geometry|receipt)_(Error|TypeError|SecurityError|NetworkError|CompileError|LinkError|RuntimeError|DOMException|RangeError|Other))$/.test(d.code));diag(d.code);return}
   stage="worker_result";need(d.kind==="result"''')
s=rep(s,'   if(closed)return;worker.terminate();','   diag("worker_receipt_hash_ok");if(closed)return;worker.terminate();')
s=rep(s,'  }catch(_){held()}};\n  worker.postMessage','  }catch(e){diag("shell_exception_"+stage+"_"+exceptionClass(e));held()}};\n  worker.postMessage')
s=rep(s,'  worker.postMessage({kind:"run"','  diag("worker_run_post");worker.postMessage({kind:"run"')
s=rep(s,'   init=JSON.parse(e.data);','   stage="init_scope";init=JSON.parse(e.data);')
s=rep(s,'   port=e.ports[0];port.onmessage','   diag("init_scope_ok");port=e.ports[0];port.onmessage')
s=rep(s,'    if(closed)return;const d=JSON.parse','    stage="port_message";if(closed)return;const d=JSON.parse')
s=rep(s,'     need(!launching&&worker===null&&d.seq===seq','     stage="chunk_order";need(!launching&&worker===null&&d.seq===seq')
s=rep(s,'parts.push(d.data);send({kind:"ack",seq:seq++});','parts.push(d.data);if(seq===0||seq%8===0)diag("worker_chunk_"+seq);send({kind:"ack",seq:seq++});')
s=rep(s,'     need(!launching&&worker===null&&d.count===seq','     stage="worker_finish_scope";need(!launching&&worker===null&&d.count===seq')
s=rep(s,'   }catch(_){held()}};port.start();send({kind:"ready"});','   }catch(e){diag("shell_exception_"+stage+"_"+exceptionClass(e));held()}};port.start();diag("port_ready");send({kind:"ready"});')
s=rep(s,'  }catch(_){held()}','  }catch(e){diag("shell_exception_"+stage+"_"+exceptionClass(e));held()}')
assert b'</script' not in s.lower().encode()
digest=base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
csp=f"default-src 'none'; script-src 'sha256-{digest}' 'wasm-unsafe-eval'; worker-src blob:; connect-src 'none'; base-uri 'none'; form-action 'none'; frame-src 'none'; object-src 'none'"
html=f'<!doctype html><meta charset=utf-8><meta http-equiv="Content-Security-Policy" content="{csp}"><script>'.encode()+s.encode()+b'</script>'
(out/'shell.html').write_bytes(html);shell_sha=sha(html)
h=get('geometry-mobile/OfflineGeometryHost070.java').replace('574fe93d0a2fb275f7416ef7c784f76e62418f50b679449f15ce9549fd60553d',worker_sha).replace('81a5004c75201c68bf3c1a434e9a7474ba18d2ee20d1a6f0bb7d54fc455ba97c',shell_sha)
h=rep(h,'private boolean finished,started,verifying,resultStarted,readySeen,workerFinished;','private boolean finished,started,verifying,resultStarted,readySeen,workerFinished;private String stage="init";private int eventCount;')
h=rep(h,'private final Runnable timeout=new Runnable(){public void run(){hold();}};','private final Runnable timeout=new Runnable(){public void run(){diag("deadline");hold();}};')
h=rep(h,' static void need(boolean b)',' private void diag(String s){if(eventCount++<160&&s.matches("[a-zA-Z0-9_]{1,110}"))android.util.Log.i("BobGeometry070","HOST_"+s);}\n static void need(boolean b)')
h=rep(h,'  view.setWebViewClient(new WebViewClient(){','''  view.setWebChromeClient(new WebChromeClient(){@Override public boolean onConsoleMessage(ConsoleMessage m){String msg=m.message();if(msg!=null&&msg.matches("BOBGEOM070_[a-zA-Z0-9_]{1,90}"))diag(msg);return true;}});
  view.setWebViewClient(new WebViewClient(){''')
h=rep(h,'onRenderProcessGone(WebView w,RenderProcessGoneDetail d){hold();return true;}','onRenderProcessGone(WebView w,RenderProcessGoneDetail d){diag("renderer_gone_"+(finished?"after_finish":"active")+"_crash_"+d.didCrash());hold();return true;}')
h=rep(h,'if(finished||started)return;if(!PAGE.equals(u)){hold();return;}started=true;','if(finished||started)return;stage="page_finished";if(!PAGE.equals(u)){diag("page_url_mismatch");hold();return;}started=true;diag("page_origin_ok");')
h=rep(h,'     view.postWebMessage','     stage="init_post";diag("init_source_hash_checked");view.postWebMessage')
h=rep(h,'    }catch(Exception e){hold();}','    }catch(Exception e){diag("init_exception_"+stage);hold();}')
h=rep(h,'  if(start>=workerEncoded.length()){','  if(start>=workerEncoded.length()){diag("worker_all_chunks_acked_"+workerSeq);')
h=rep(h,'   switch(m.getString("kind")){','   String kind=m.getString("kind");stage=Arrays.asList("ready","ack","result_start","result_chunk","done","held").contains(kind)?kind:"unknown";\n   switch(kind){')
h=rep(h,'readySeen=true;workerChunk();','readySeen=true;diag("ready");workerChunk();')
h=rep(h,'workerSeq++;workerChunk();','workerSeq++;if(workerSeq==1||workerSeq%8==0)diag("ack_"+workerSeq);workerChunk();')
h=rep(h,'resultStarted=true;resultSize','diag("result_start");resultStarted=true;resultSize')
h=rep(h,'result.setLength(0);verifying=true;','result.setLength(0);verifying=true;diag("receipt_hash_verified");')
h=rep(h,'if(finished)return;if(ok){finish();callback.result(b);}else hold();','if(finished){diag("late_verifier_suppressed");return;}if(ok){diag("semantic_verified");finish();callback.result(b);}else{diag("semantic_held");hold();}')
h=rep(h,'  }catch(Exception e){hold();}','  }catch(Exception e){diag("port_reject_"+stage);hold();}')
h=rep(h,'private void hold(){if(finished)return;','private void hold(){if(finished)return;diag("hold_"+stage);')
h=rep(h,'  if(finished)return;finished=true;','  if(finished)return;diag("cleanup_"+stage);finished=true;')
(out/'OfflineGeometryHost070.java').write_text(h)
smoke=get('geometry-native/GeometrySmoke070.java')
(out/'GeometrySmoke070.java').write_text(smoke)
run=get('geometry-native/run-native.sh')
# Explicitly record no claim of disconnected device. Do not change service state further.
run=rep(run,'adb shell svc wifi disable\nadb shell svc data disable','adb shell svc wifi disable\nadb shell svc data disable\n# Ethernet may remain active; this is a permissionless-app test, not a fully disconnected device.')
run=rep(run,'adb shell dumpsys connectivity | grep -i "Active default network" > "$result/connectivity.txt" || true','adb shell dumpsys connectivity | grep -i "Active default network" > "$result/connectivity.txt" || true\nadb shell settings get global wifi_on > "$result/wifi.txt"\nadb shell settings get global mobile_data > "$result/mobile-data.txt"')
(out/'run-native.sh').write_text(run)
assert len(w.encode())<=1000000 and len(html)<=8192
test=(B/'geometry-mobile/test_shell.mjs').read_text()
assert sha(test.encode())=="c55d1d9c6ed42a2ce6821642677ac955031a0d1bbc935a8044a1d2c08434779d"
test=test.replace("new URL('./private_shell070.js',import.meta.url)","new URL('./shell.html',import.meta.url)").replace(",'utf8');\nconst workerUrl",",'utf8').split('<script>',2)[1].split('</script>',1)[0];\nconst workerUrl")
test=test.replace("./scratch/geometry-worker.mjs","./geometry-worker.mjs").replace("./node_adapter.mjs","../../geometry-mobile/node_adapter.mjs").replace("../geometry-revision/","../../geometry-revision/").replace("../geometry/","../../geometry/")
test=test.replace("vm.createContext({window:", "vm.createContext({console:{info(x){if(/^BOBGEOM070_[a-zA-Z0-9_]{1,90}$/.test(x))console.log(x)}},window:")
(out/'test_shell.mjs').write_text(test)
print(json.dumps({'worker_sha256':worker_sha,'worker_bytes':len(w.encode()),'shell_sha256':shell_sha,'shell_bytes':len(html),'host_sha256':sha(h.encode()),'exact_golden_fixture_sha256':sha(smoke.encode()),'csp_policy':csp},sort_keys=True))
