"""Opt-in real production public provider + actual bounded source bodies.
Fixed non-personal public question, no credentials, no raw page text exported.
"""
import json,sys,time
import web_search,public_web,goal_public_research068 as goal
QUESTION="Co to jest fotosynteza?"
Q="fotosynteza"
def run():
    events=[];reads=[]
    general,specialized,search,read=web_search.general_html,web_search.specialized,web_search.search,public_web.read_url
    def observe(label,fn,*args):
        t=time.monotonic()
        try:
            result=fn(*args);events.append({"provider":label,"status":"ok","count":len(result.get("links",[])),"ms":round((time.monotonic()-t)*1000)});return result
        except Exception as e:
            import search_failure068
            events.append({"provider":label,"status":"failed","error_class":type(e).__name__,"reason":search_failure068.reason(e),"ms":round((time.monotonic()-t)*1000)});raise
    def bounded(q):
        if q!=Q:raise ValueError("fixed smoke query only")
        result=search(q)
        return {**result,"links":result["links"][:3]}
    def observed_read(url):
        if len(reads)>=3:raise ValueError("fixed smoke read bound")
        try:
            page=read(url);reads.append({"url":page["url"],"status":"actual_body_read"});return page
        except Exception as e:reads.append({"url":url,"status":"failed","reason":public_web.issue(e)});raise
    try:
        web_search.general_html=lambda q:observe("DuckDuckGo",general,q)
        web_search.specialized=lambda scope,q:observe(scope,specialized,scope,q)
        web_search.search=bounded;public_web.read_url=observed_read
        text,a=goal.run(QUESTION,Q,"natural")
    finally:
        web_search.general_html=general;web_search.specialized=specialized;web_search.search=search;public_web.read_url=read
    proof=(a or {}).get("source_synthesis068",{});urls=(a or {}).get("sources",[])
    verified=len(proof.get("full_sources",[]))>=2 and len({r["url"] for r in reads if r["status"]=="actual_body_read"})>=2
    print(json.dumps({"fixed_question":QUESTION,"provider_attempts":events,"actual_read_attempts":reads,"retained_urls":urls,"source_evidence_state":proof.get("state"),"full_sources":proof.get("full_sources",[]),"live_multi_source_verified":verified},ensure_ascii=False))
    if not verified:
        if not urls:print(text)
        print("LIVE_UNVERIFIED: no claim of actual multi-source success.")
        return 1
    print("PASS actual public provider results and at least two matching indexed body captures. Not a truth/currentity or independent-publisher guarantee.")
    return 0
if __name__=="__main__":
    if sys.argv[1:]!=["--live-public-search-smoke"]:raise SystemExit("Explicit opt-in --live-public-search-smoke required.")
    raise SystemExit(run())
