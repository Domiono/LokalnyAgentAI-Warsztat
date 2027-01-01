"""Deterministic category-only overlay from last actually measured driver. No launch."""
from pathlib import Path
D=Path(__file__).parent;s=(D/'prior_driver.py').read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a));s=s.replace(a,b)
replace('from schema_contract import SCHEMA\nfrom literal_compiler071 import SKETCH, compact_slots','from category_contract import SCHEMA')
replace('CTX=2048;OUT=384','CTX=2048;OUT=64')
replace("REQUESTS_SHA='b030c120f8464d25f655d2653e63dadc9266fad5fecdd5d0d23e20dbf41104bf'","REQUESTS_SHA='04c0fa22c5984e01faa9c2ca064511c71b0067ca38b49ce766d85cbe9d13148b'")
a=s.index('def variant_payload(');b=s.index('def request(',a);s=s[:a]+s[b:]
replace('def request(api,ids,n,variant):','def request(api,ids,n):')
replace("'json_schema':SCHEMA if variant=='A' else SKETCH}","'json_schema':SCHEMA}")
replace('def grammar(r,variant):','def grammar(r):')
a=s.index(' for v in ((');b=s.index(' return g',a);s=s[:a]+" for v in ('category','T','R','W','P','A','G','M','U'):\n  must(v in g,'native grammar omitted '+v)\n"+s[b:]
replace('def preflight_result(r,ids,variant):','def preflight_result(r,ids):');replace('g=grammar(r,variant);n=r.get','g=grammar(r);n=r.get')
replace('def summary(r,g,ids,elapsed,variant):','def summary(r,g,ids,elapsed):');replace("must(grammar(r,variant)==g,'native grammar changed')","must(grammar(r)==g,'native grammar changed')")
replace("must(len(req)==18 and all(set(x)=={'id','context','text'} for x in req) and [x['id'] for x in req]==[f'{i:02}' for i in range(1,19)],'blind input')","must(len(req)==28 and all(set(x)=={'id','context','text'} for x in req) and [x['id'] for x in req]==[f'{i:02}' for i in range(1,29)],'blind input')")
a=s.index(" systems={'A':");b=s.index(" result={'arm':",a);s=s[:a]+" system=(bundle/'system.txt').read_text();reference_system=(bundle/'reference_system.txt').read_text();rows=[];measure=[];template={'reference':pins['reference']['bielik_neutral']}\n"+s[b:]
a=s.index("   pre={'id':'preflight'");b=s.index("   guard.check();result['status']='COMPLETE_MEASUREMENT'",a)
s=s[:a]+'''   pre={'id':'preflight','context':'','text':'Cześć.'}
   # Verify exact prior actual embedded template/token reference, no generation.
   ids,ph,th=rendered(api,reference_system,pre,template);result['reference_preflight']={'prompt_tokens':len(ids),'prompt_sha256':ph,'tokens_sha256':th,'generated':0,'scored':False,'embedded_template_shell_exact':True}
   ids,ph,th=rendered(api,system,pre,template);x=request(api,ids,1);g,n=preflight_result(x,ids)
   result['grammar_sha256']=digest(g.encode());result['preflight']={'prompt_tokens':len(ids),'prompt_sha256':ph,'tokens_sha256':th,'generated':n,'requested_max':1,'stop_type':x['stop_type'],'scored':False,'embedded_template_shell_exact':True}
   for c in req:
    guard.check();ids,ph,th=rendered(api,system,c,template);startcase=time.monotonic();r=request(api,ids,OUT)
    q,m=summary(r,g,ids,time.monotonic()-startcase);rows.append({'id':c['id'],**q});measure.append({'id':c['id'],'prompt_sha256':ph,'tokens_sha256':th,'embedded_template_shell_exact':True,**m})
    print('CASE',c['id'],'tokens',m['generated_tokens'],'ms',round(m['wall_ms'],1),'stop',m['stop_type'],flush=True)
'''+s[b:]
replace("expected=[(c['id'],v) for i,c in enumerate(req) for v in (('A','C') if i%2==0 else ('C','A'))];result['not_run']=[{'id':i,'variant':v} for i,v in expected if (i,v) not in {(r['id'],r['variant']) for r in rows}]","expected=[c['id'] for c in req];result['not_run']=[i for i in expected if i not in {r['id'] for r in rows}]")
replace('if len(rows)!=36 or not result.get','if len(rows)!=28 or not result.get')
replace("result['latency']={v:{k:{'p50':pct([x[k] for x in measure if x['variant']==v],.5),'p95':pct([x[k] for x in measure if x['variant']==v],.95)} for k in ('wall_ms','prompt_ms','predicted_ms','predicted_per_second','prompt_tokens','generated_tokens')} for v in ('A','C')}","result['latency']={k:{'p50':pct([x[k] for x in measure],.5),'p95':pct([x[k] for x in measure],.95)} for k in ('wall_ms','prompt_ms','predicted_ms','predicted_per_second','prompt_tokens','generated_tokens')}")
(D/'category_driver.py').write_text(s)
