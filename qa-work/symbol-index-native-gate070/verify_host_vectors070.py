"""One-shot exact host C worker vectors; no project or arbitrary user input."""
import base64,hashlib,json,pathlib,subprocess
from elf_gate070 import check
ROOT=pathlib.Path(__file__).resolve().parent
worker=ROOT/'built/parser_worker070'
print('Actual host ELF',check(worker.read_bytes(),'x86_64',android=False),flush=True)
rows=json.loads((ROOT/'native-vectors.json').read_text())
assert len(rows)==10 and sum(v['returncode']==0 for v in rows)==6
for v in rows:
 raw=base64.b64decode(v['input_b64'],validate=True) if v['input_b64'] is not None else bytes([v['input_repeat']['byte']])*v['input_repeat']['count']
 assert len(raw)==v['input_bytes'] and hashlib.sha256(raw).hexdigest()==v['input_sha256'] and v['lang'] in ('cpp','kotlin','gdscript')
 p=subprocess.run([str(worker),v['lang']],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=3,env={'LANG':'C'})
 assert not p.stderr and p.returncode==v['returncode'] and len(p.stdout)==v['stdout_bytes'] and hashlib.sha256(p.stdout).hexdigest()==v['stdout_sha256']
 print('PASS host',v['lang'],v['input_sha256'],p.returncode,v['stdout_sha256'],flush=True)
print('PASS ten actual host vectors; six syntax trees, four holds',flush=True)
