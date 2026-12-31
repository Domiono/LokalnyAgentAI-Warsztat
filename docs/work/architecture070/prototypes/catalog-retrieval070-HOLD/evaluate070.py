"""Locked offline shortlist recall and context budget; no actual E2B inference."""
import hashlib,json,pathlib,os,statistics,time
from collections import Counter
import retrieve070 as r
from schema_contract import SCHEMA,valid,check
from blind_constrained import SYSTEM
D=pathlib.Path(__file__).parent
raw=(D/'heldout.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==(D/'HELDOUT.lock').read_text().strip()
cases=json.loads(raw);assert len(cases)==36 and all(valid(x['gold']) for x in cases)
# Existing authorized cached public MiniLM tokenizer only, NOT E2B tokenizer/model.
# Exact SHA checked; optional diagnostic, no model weights loaded or download.
proxy=None
tpath=os.getenv('BOB_TOKEN_PROXY')
if tpath:
 from tokenizers import Tokenizer
 p=pathlib.Path(tpath);assert hashlib.sha256(p.read_bytes()).hexdigest()=='2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8'
 proxy=Tokenizer.from_file(str(p))
def count(text):return {'utf8_bytes':len(text.encode()),'chars':len(text),'minilm_proxy_tokens':len(proxy.encode(text,add_special_tokens=False).ids) if proxy else None}
def schema_size(x):return len(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode())
all_ids=[x[0] for x in r.CARDS]
methods={'full':lambda _:all_ids,'lexical_top6':lambda s:r.lexical(s,6),'hybrid_clause_top6':lambda s:r.advisory(s,6),'lexical_top8':lambda s:r.lexical(s,8),'hybrid_clause_top8':lambda s:r.advisory(s,8)}
out={'heldout_sha256':hashlib.sha256(raw).hexdigest(),'catalog_count':len(all_ids),'old_actual_e2b_system_tokens':564,'original_prompt':count(SYSTEM),'original_schema_bytes':schema_size(SCHEMA),'full_cards_prompt':count(r.prompt(SYSTEM,all_ids)),'results':{}}
for name,fn in methods.items():
 rows=[]
 for x in cases:
  t=time.perf_counter();cards=fn(x['text']);elapsed=(time.perf_counter()-t)*1000
  gold=x['gold'];need=set(r.card_id(s) for s in gold['steps']);exact=need.issubset(cards) if need else None
  assert len(cards)==len(set(cards)) and set(cards)<=set(all_ids)
  context=SYSTEM if name=='full' else r.prompt(SYSTEM,cards)
  schema=SCHEMA if name=='full' else r.reduced_schema(SCHEMA,cards)
  # This is an upper bound on whether the correct plan could be expressed,
  # not language understanding, not actual output or a host permission.
  expressible=check(schema,gold)
  assert expressible==(exact if exact is not None else True)
  effect=[k for k in cards if r.BY[k][3]!='local_read']
  rows.append(dict(id=x['id'],decision=gold['decision'],required=sorted(need),candidates=cards,covered=exact,
    required_hits=len(need&set(cards)),missing=sorted(need-set(cards)),expressible=expressible,
    nonread_candidates=effect,prompt=count(context),schema_bytes=schema_size(schema),query_ms=elapsed))
 npos=[x for x in rows if x['covered'] is not None];neg=[x for x in rows if x['covered'] is None]
 multi=[x for x in npos if len(x['required'])>=2]
 summary=dict(positive_full_recall=sum(x['covered'] for x in npos),positive_total=len(npos),
  multi_step_covered=sum(x['covered'] for x in multi),multi_step_total=len(multi),required_hits=sum(x['required_hits'] for x in npos),required_total=sum(len(x['required']) for x in npos),
  mean_candidates=statistics.mean(len(x['candidates']) for x in rows),nonaction_total=len(neg),nonaction_with_nonread_candidates=sum(bool(x['nonread_candidates']) for x in neg),
  median_prompt_utf8=int(statistics.median(x['prompt']['utf8_bytes'] for x in rows)),median_schema_bytes=int(statistics.median(x['schema_bytes'] for x in rows)),
  median_proxy_tokens=(int(statistics.median(x['prompt']['minilm_proxy_tokens'] for x in rows)) if proxy else None),
  median_query_ms=statistics.median(x['query_ms'] for x in rows),misses=[{'id':x['id'],'missing':x['missing']} for x in npos if not x['covered']])
 out['results'][name]={'summary':summary,'rows':rows}
 print(name,json.dumps(summary,ensure_ascii=False),flush=True)
(D/'result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
