"""Recompute context proxy only; the bundled tokenizer has truncation=128.
No retrieval/ranking/holdout changes after the first actual run.
"""
import os,json,pathlib,statistics,hashlib
from tokenizers import Tokenizer
from blind_constrained import SYSTEM
import retrieve070 as r
D=pathlib.Path(__file__).parent
raw=(D/'heldout.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==(D/'HELDOUT.lock').read_text().strip()
p=pathlib.Path(os.environ['BOB_TOKEN_PROXY'])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8'
t=Tokenizer.from_file(str(p));prior=t.truncation
assert prior and prior['max_length']==128
t.no_truncation();t.no_padding()
def tokens(q):return len(t.encode(q,add_special_tokens=False).ids)
out=json.loads((D/'result.json').read_text())
out['proxy_warning']='Original retrieval run proxy counts were truncated at 128 by tokenizer asset configuration; corrected untruncated MiniLM proxy only, not E2B tokens.'
out['original_prompt']['minilm_proxy_tokens']=tokens(SYSTEM)
out['full_cards_prompt']['minilm_proxy_tokens']=tokens(r.prompt(SYSTEM,[x[0] for x in r.CARDS]))
for name,record in out['results'].items():
 for row in record['rows']:
  prompt=SYSTEM if name=='full' else r.prompt(SYSTEM,row['candidates'])
  assert row['prompt']['utf8_bytes']==len(prompt.encode())
  row['prompt']['minilm_proxy_tokens']=tokens(prompt)
 record['summary']['median_proxy_tokens']=int(statistics.median(x['prompt']['minilm_proxy_tokens'] for x in record['rows']))
 assert record['summary']['median_proxy_tokens']>128
 print(name,record['summary']['median_proxy_tokens'])
(D/'result-corrected-proxy.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('PASS corrected untruncated MiniLM proxy only; all original ranking/recall/byte counts unchanged.')
