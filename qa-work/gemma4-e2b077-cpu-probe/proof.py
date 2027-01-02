"""Bounded proof-only output; no weights, archives, cache or runner environment."""
import base64,hashlib,json,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parent/'gemma4-runner-HOLD'
raw=root/'actual-responses.jsonl'
if raw.is_file():
 assert raw.stat().st_size<=512*1024
 subprocess.run([sys.executable,'-I',str(root/'score077.py')],check=True)
for name,cap in [('actual-monitor.json',4096),('actual-stages.jsonl',16384),('actual-responses.jsonl',512*1024),('exact-score.json',256*1024)]:
 p=root/name
 if not p.is_file():continue
 b=p.read_bytes();assert len(b)<=cap
 h=hashlib.sha256(b).hexdigest(); print('BOB077_SYNTHETIC_PROOF',name,len(b),h)
 for i in range(0,len(b),3072):print('BOB077_SYNTHETIC_BLOCK',name,i,base64.b64encode(b[i:i+3072]).decode())
log=root/'actual-runtime.log'
if log.is_file():
 b=log.read_bytes(); print('BOB077_RUNTIME_LOG',len(b),hashlib.sha256(b).hexdigest())
 # Only exact known allocator error or bounded final error type; no arbitrary native paths/URLs.
 if b'NumCPUs: maybe_cpus.has_value() (false)' in b: print('BOB077_RUNTIME_BOUNDARY tcmalloc NumCPUs abort')
 else: print('BOB077_RUNTIME_BOUNDARY see exit and stages; native text withheld')
