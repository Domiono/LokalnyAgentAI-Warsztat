"""Optional actual public-source smoke. Run only explicitly; no search engine or credentials.
Stable official docs; fixed public query; does not store raw page contents or use paid service.
"""
import json,sys
import public_web,research,research_more054,research_synthesis068 as synthesis
URLS=["https://docs.python.org/3/library/json.html","https://www.rfc-editor.org/rfc/rfc8259.html"]
Q="JSON"
def run():
 visited=[];ok=[]
 def reader(url):
  if url not in URLS:raise ValueError("unexpected official URL")
  visited.append(url);page=public_web.read_url(url)
  if page["url"]!=url:raise ValueError("official address redirected")
  ok.append(url);return page
 # local fixed candidate list: no external search engine query or paid provider.
 found={"query":Q,"provider":"Fixed official public URLs (no search provider)","links":[{"url":u,"label":"Official public documentation","snippet":""} for u in URLS]}
 _,links,sources=research.run(Q,Q,search=lambda q:found,reader=reader,prefer_full=True)
 anchor=research_more054.anchor(Q,links,sources)
 result,_,_=synthesis.assess(anchor,Q)
 verified=(set(ok)==set(URLS) and set(links)==set(URLS) and result["full_sources"]==[1,2])
 print(json.dumps({"fixed_query":Q,"attempted":visited,"actual_public_reads":ok,"retained":links,"evidence_state":result["state"],"full_source_ids":result["full_sources"],"live_verified":verified},ensure_ascii=False))
 if not verified:
  print("LIVE_UNVERIFIED: no claim of actual multi-source success.")
  return 1
 print("PASS actual public HTTPS read of both fixed official sources; two matching body captures, no claim of truth/current/independent publishers.")
 return 0
if __name__=="__main__":
 if sys.argv[1:]!=["--live-public-smoke"]:raise SystemExit("Explicit opt-in --live-public-smoke required.")
 raise SystemExit(run())
