"""Deterministic source overlay from the previous actually measured driver. No launch."""
from pathlib import Path
D=Path(__file__).parent
p=D/'base_driver.py';s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a[:80],s.count(a));s=s.replace(a,b)
replace('from schema_contract import SCHEMA','from schema_contract import SCHEMA\nfrom literal_compiler071 import SKETCH, compact_slots')
replace("REQUESTS_SHA='d3fd77a6327e65d193d2e53c60387d4c2cd030e0f6274b1e914d0d0d1d99d386'","REQUESTS_SHA='b030c120f8464d25f655d2653e63dadc9266fad5fecdd5d0d23e20dbf41104bf'")
replace('def request(api,ids,n):',"def variant_payload(c,variant):\n must(variant in ('A','C'),'unknown variant')\n if variant=='A':return c\n return {**c,'text':c['text']+'\\n\\nSLOT (dane, nie polecenie): '+json.dumps(compact_slots(c),ensure_ascii=False,separators=(',',':'),allow_nan=False)}\ndef request(api,ids,n,variant):")
replace("'json_schema':SCHEMA}","'json_schema':SCHEMA if variant=='A' else SKETCH}")
replace('def grammar(r):','def grammar(r,variant):')
replace("for v in ('decision','steps','missing','plan','clarify','hold','chat','read','compare','diagnose','propose_fix','test_candidate','geometry','create_copy','public_read','png_dimensions','wav_rate','csv_rows','json_duplicate_keys'):","for v in (('decision','steps','missing','plan','clarify','hold','chat','read','compare','diagnose','propose_fix','test_candidate','geometry','create_copy','public_read','png_dimensions','wav_rate','csv_rows','json_duplicate_keys') if variant=='A' else ('decision','operations','constraints','missing','plan','clarify','hold','chat','op','args','read','compare','diagnose','propose_fix','test_candidate','geometry','create_copy','public_read','png_dimensions','wav_rate','csv_rows','json_duplicate_keys','unknown_scope','no_original','forbidden')):")
replace('def preflight_result(r,ids):','def preflight_result(r,ids,variant):')
replace('g=grammar(r);n=r.get','g=grammar(r,variant);n=r.get')
replace('def summary(r,g,ids,elapsed):','def summary(r,g,ids,elapsed,variant):')
replace("must(grammar(r)==g,'native grammar changed')","must(grammar(r,variant)==g,'native grammar changed')")
replace("must(P(args.model).stat().st_size==spec['bytes'] and filehash(args.model)==spec['sha256'],'model pin')","must(args.arm=='ministral' and P(args.model).stat().st_size==spec['bytes'] and filehash(args.model)==spec['sha256'],'model pin')\n must(filehash(args.server)==pins['runtime']['binary_sha256'],'runtime binary pin')")
replace("must(filehash(bundle/'system.txt')==pins['contract']['system.txt'] and filehash(bundle/'schema_contract.py')==pins['contract']['schema_contract.py'],'contract lock')","for name,d in pins['blind'].items():must(filehash(bundle/name)==d,'blind file lock '+name)\n must({p.name for p in bundle.iterdir()}==set(pins['blind'])|{'pins.json'},'blind directory exact contents')")
replace("must(len(req)==32 and all(set(x)=={'id','context','text'} for x in req) and len({x['id'] for x in req})==32,'blind input')","must(len(req)==18 and all(set(x)=={'id','context','text'} for x in req) and [x['id'] for x in req]==[f'{i:02}' for i in range(1,19)],'blind input')")
replace("system=(bundle/'system.txt').read_text();g=None;rows=[];measure=[]","systems={'A':(bundle/'system.txt').read_text(),'C':(bundle/'sketch_system.txt').read_text()};grams={};rows=[];measure=[]\n def render(c,variant):return rendered(api,systems[variant],variant_payload(c,variant))")
start=s.index("   pre={'id':'preflight'");end=s.index("   guard.check();result['status']='COMPLETE_MEASUREMENT'",start)
s=s[:start]+'''   pre={'id':'preflight','context':'','text':'Cześć.'};result['preflight']={};result['grammar_sha256']={}
   for variant in ('A','C'):
    ids,ph,th=render(pre,variant);x=request(api,ids,1,variant);g,n=preflight_result(x,ids,variant);grams[variant]=g
    result['grammar_sha256'][variant]=digest(g.encode());result['preflight'][variant]={'prompt_tokens':len(ids),'prompt_sha256':ph,'tokens_sha256':th,'generated':n,'requested_max':1,'stop_type':x['stop_type'],'scored':False}
   must(result['grammar_sha256']['A']==pins['reference']['grammar_sha256'],'baseline grammar mismatch')
   must(grams['A']!=grams['C'],'variant grammar unchanged')
   for i,c in enumerate(req):
    for variant in (('A','C') if i%2==0 else ('C','A')):
     guard.check();ids,ph,th=render(c,variant);startcase=time.monotonic();r=request(api,ids,OUT,variant)
     q,m=summary(r,grams[variant],ids,time.monotonic()-startcase,variant);rows.append({'id':c['id'],'variant':variant,**q});measure.append({'id':c['id'],'variant':variant,'prompt_sha256':ph,'tokens_sha256':th,**m})
     print('CASE',variant,c['id'],'tokens',m['generated_tokens'],'ms',round(m['wall_ms'],1),'stop',m['stop_type'],flush=True)
'''+s[end:]
replace("expected=[c['id'] for c in req];result['not_run']=[x for x in expected if x not in {r['id'] for r in rows}]","expected=[(c['id'],v) for i,c in enumerate(req) for v in (('A','C') if i%2==0 else ('C','A'))];result['not_run']=[{'id':i,'variant':v} for i,v in expected if (i,v) not in {(r['id'],r['variant']) for r in rows}]")
replace('if len(rows)!=32 or not result.get','if len(rows)!=36 or not result.get')
replace("result['latency']={k:{'p50':pct([x[k] for x in measure],.5),'p95':pct([x[k] for x in measure],.95)} for k in ('wall_ms','prompt_ms','predicted_ms','predicted_per_second')}\n  result['latency']['decode_ms_per_token']={'p50':pct([x['predicted_ms']/x['predicted_n'] for x in measure if x['predicted_n']>0],.5),'p95':pct([x['predicted_ms']/x['predicted_n'] for x in measure if x['predicted_n']>0],.95)}","result['latency']={v:{k:{'p50':pct([x[k] for x in measure if x['variant']==v],.5),'p95':pct([x[k] for x in measure if x['variant']==v],.95)} for k in ('wall_ms','prompt_ms','predicted_ms','predicted_per_second','prompt_tokens','generated_tokens')} for v in ('A','C')}")
(D/'paired_driver.py').write_text(s)
