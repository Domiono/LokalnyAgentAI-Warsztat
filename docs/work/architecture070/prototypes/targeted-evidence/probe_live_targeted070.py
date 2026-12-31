"""REVIEW ONLY: distinct fixed official targeted evidence proof.
One exact Sphinx public index and one selected HTML page. No retry/general
provider, credentials, private text, or artifact upload. Original result kept.
"""
import json,hashlib,time
import docs_discovery,public_web,research,research_stop059
from public_discovery070 import Plan,plan_record
from public_evidence070 import Capture,CaptureAuthority,capture,digest,require
from coordinator070 import Criterion,HostGoal,evaluate
from target_evidence070 import targets,capture_target,verify_target

ROOT='https://docs.python.org/3/'
URL='https://docs.python.org/3/library/pathlib.html'
FRAGMENT='pathlib.PurePath'
QUESTION='Jak działa Python pathlib PurePath?'
KEY=b'\x11'*32 # synthetic proof key only
def refs(values):
    return [{'id':c['id'],'state':c['state'],'refs':[{'url':e['url'],'span_sha':e['ref']['span_sha'],'body_sha':e['ref']['body_sha']} for e in c['evidence']]} for c in values]
def run(*,fetcher=docs_discovery.fetch,reader=public_web.read_url):
    result={'mode':'real_official_targeted_evidence','truth_verified':False,'inventory':'unavailable','body':'unavailable','targeted':'held','completion':'missing_criteria'}
    q=research.query(QUESTION)
    p=Plan('public-targeted-smoke',1,1,QUESTION,q,'natural',(Criterion('symbol','literal',('PurePath',)),Criterion('filesystem_context','literal',('filesystem',))),True)
    rec=plan_record(p);psha=digest(rec);active=lambda x:x==psha
    try:
        # Fixed approved identity, verified from actual inventory not a guessed URL.
        final,inv=fetcher(ROOT);require(final==ROOT)
        result.update(inventory='retrieved',inventory_bytes=len(inv),inventory_sha256=hashlib.sha256(inv).hexdigest())
        found=[t for t in targets(p,ROOT,inv,'PurePath') if t.name==FRAGMENT and t.fragment==FRAGMENT and t.url==URL]
        require(len(found)==1);target=found[0]
        result.update(url=target.url,fragment=target.fragment,target=target.__dict__)
        observed=[]
        def record(actual,raw,ctype,page):
            require(not observed and actual==URL and page.get('url')==URL and public_web._mime(ctype)=='text/html')
            require(type(raw)is bytes and 0<len(raw)<=public_web.MAX_BYTES)
            observed.append(Capture(URL,actual,raw))
        page=reader(URL,capture_html=record)
        require(len(observed)==1 and page.get('url')==URL)
        o=observed[0];at=int(time.time()*1000);rawsha=hashlib.sha256(o.raw).hexdigest()
        result.update(body='captured',body_bytes=len(o.raw),body_sha256=rawsha)
        # Compare baseline and targeted extraction on identical actual bytes.
        goal=HostGoal(p.scope,p.question,p.query,p.criteria,(URL,),True)
        try:
            old=capture(KEY,CaptureAuthority(p.scope,p.question,p.query,(URL,),True),[o],at)
            result['legacy']={'rows':len(old['body']['sources'][0]['rows']),'receipt_sha':digest(old),'criteria':refs(evaluate(KEY,goal,[old],at))}
        except (ValueError,TypeError):
            result['legacy']={'rows':0,'state':'held'}
        targeted=capture_target(KEY,p,ROOT,inv,target,o,at,active,enabled=True)
        require(verify_target(KEY,p,ROOT,inv,target,o,targeted,at,active,enabled=True))
        b=targeted['body'];s=b['source_receipt']['body']['sources'][0]
        require(s['raw_sha']==rawsha and s['url']==URL and b['truth_verified'] is False)
        result.update(targeted='captured_verified_observation',same_raw_verified=True,
            targeted_rows=len(s['rows']),targeted_receipt_sha=digest(targeted),criteria=refs(b['criteria']),
            completion='observed_context_only' if all(c['state'] in ('observed_context_only','conflicting_declarations') for c in b['criteria']) else 'missing_criteria')
    except Exception as e:
        result['failure_type']=type(e).__name__
        if isinstance(e,OSError):result['errno']=e.errno
    return result
def main():
    result=run();print(json.dumps(result,ensure_ascii=False,sort_keys=True))
    return 0 if result['targeted']=='captured_verified_observation' else 2
if __name__=='__main__':raise SystemExit(main())
