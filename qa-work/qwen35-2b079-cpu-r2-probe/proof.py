"""Bounded synthetic proof only. No raw runtime logs, paths, weights, archives or keys."""
import base64,hashlib,json,pathlib,subprocess,sys
p=pathlib.Path(__file__).resolve().parent
if (p/'actual-responses.jsonl').is_file():subprocess.run([sys.executable,'-B','-I',str(p/'score.py')],check=True)
rows=[]
for name,cap in [('runtime-preflight.json',256*1024),('actual-monitor.json',8192),('actual-api-schema.jsonl',256*1024),('actual-stages.jsonl',65536),('actual-responses.jsonl',512*1024),('exact-score.json',65536)]:
 f=p/name
 if not f.is_file():continue
 assert not f.is_symlink() and f.resolve()==f
 b=f.read_bytes();assert len(b)<=cap;h=hashlib.sha256(b).hexdigest();rows.append({'name':name,'bytes':len(b),'sha256':h})
 print('BOB079_SYNTHETIC_PROOF',name,len(b),h)
 for i in range(0,len(b),3072):print('BOB079_SYNTHETIC_BLOCK',name,i,base64.b64encode(b[i:i+3072]).decode())
log=p/'actual-runtime.log'
if log.is_file():
 assert not log.is_symlink();b=log.read_bytes();assert len(b)<=8*1024**2
 print('BOB079_RUNTIME_LOG',len(b),hashlib.sha256(b).hexdigest())
 tags=[]
 for tag,needle in [('model_load_failure',b'failed to load model'),('model_architecture_unsupported',b'unknown model architecture'),('allocation_failure',b'failed to allocate'),('context_init_failure',b'failed to initialize'),('server_bind_failure',b'failed to bind')]:
  if needle in b.lower():tags.append(tag)
 print('BOB079_RUNTIME_BOUNDARY',json.dumps({'exact_recognized_log_markers':tags,'raw_log_withheld':True}))
print('BOB079_MANIFEST',json.dumps(rows,sort_keys=True))
