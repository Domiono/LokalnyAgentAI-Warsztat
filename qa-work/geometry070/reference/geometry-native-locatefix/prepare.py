"""One exact compatibility option, no altered policy/geometry/receipt."""
from pathlib import Path
import hashlib,json
P=Path(__file__).parent; B=P.parent; src=B/'geometry-native-diagnostic/generated'; out=P/'generated';out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={'geometry-worker.mjs':'ead2ce2bddba0f13d12456bdf5cfb8e20811603401d941d6110c8740d45920ac','shell.html':'7a9e2eb85d9c2843e43f3d7e7ba65cb9a4ac083ce4f96671be2e576d5f512318','OfflineGeometryHost070.java':'5d541ce15eedbc3a541771e1722fa55e249fdd52b39af9556ec977d7ed8e3009','GeometrySmoke070.java':'3512dc768f4bd3a8cc76c56456551f43f391242721678fcca40cac152f5cb2e9'}
def get(n):
 b=(src/n).read_bytes();assert sha(b)==pins[n],n;return b
w=get('geometry-worker.mjs')
old=b'Module({wasmBinary:wasm})'
new=b'Module({wasmBinary:wasm,locateFile:(name)=>{ensure(name==="manifold.wasm","wasm logical name");return "manifold.wasm"}})'
assert w.count(old)==1
# exact Emscripten source path and memory-only conditional are known;
# the new callback returns an inert logical identifier only and rejects all others.
assert b'wasmBinaryFile??=findWasmBinary();var result=await instantiateAsync(wasmBinary,wasmBinaryFile,info)' in w
assert b'if(file==wasmBinaryFile&&wasmBinary){return new Uint8Array(wasmBinary)}' in w
assert b'if(!binary&&!isFileURI(binaryFile)&&!ENVIRONMENT_IS_NODE)' in w
assert b'ensure(wasmSha==="9d749c9e04e6c2af502f2748b4f2fc667e10ecb10ed04ecd63148d8a8f001695","wasm")' in w
w=w.replace(old,new);h=sha(w);assert len(w)<1000000
(out/'geometry-worker.mjs').write_bytes(w)
shell=get('shell.html');(out/'shell.html').write_bytes(shell)
host=get('OfflineGeometryHost070.java');oldpin=pins['geometry-worker.mjs'].encode();assert host.count(oldpin)==1;host=host.replace(oldpin,h.encode());(out/'OfflineGeometryHost070.java').write_bytes(host)
fixture=get('GeometrySmoke070.java');(out/'GeometrySmoke070.java').write_bytes(fixture)
(out/'run-native.sh').write_bytes((src/'run-native.sh').read_bytes())
test_shell=(src/'test_shell.mjs').read_bytes();assert sha(test_shell)=='a2061c918219c35c5b8f5e8a7a66dfe96019998f0494b9d11715e84d5e8b711a'
assert test_shell.count(b'../../geometry-mobile/node_adapter.mjs')==1
(out/'test_shell.mjs').write_bytes(test_shell.replace(b'../../geometry-mobile/node_adapter.mjs',b'../test_adapter.mjs'))
r={'worker_sha256':h,'worker_bytes':len(w),'unchanged_shell_sha256':sha(shell),'unchanged_shell_bytes':len(shell),'host_sha256':sha(host),'unchanged_golden_fixture_sha256':sha(fixture),'run_native_sha256':sha((out/'run-native.sh').read_bytes()),'source_diagnostic_worker_sha256':pins['geometry-worker.mjs'],'wasm_sha256':'9d749c9e04e6c2af502f2748b4f2fc667e10ecb10ed04ecd63148d8a8f001695'}
print(json.dumps(r,sort_keys=True))
