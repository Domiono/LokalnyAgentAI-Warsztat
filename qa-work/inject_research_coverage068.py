"""Synthetic public search/read boundary, disposable only."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"bob-python"))
from research_coverage_fixture068 import *
src=root/"bob-android/src/pl/localagent/ai"
p=src/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobCoverage068QA","search "+query);JSONArray links=new JSONArray();'
for q,urls in [(QUERY,URLS[:2]),(QUERY2,URLS[2:4]),(QUERY3,URLS[4:])]:
 stub+=('if(query.equals('+json.dumps(q,ensure_ascii=False)+')){'+''.join('links.put(new JSONObject().put("url",'+json.dumps(u)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));' for u in urls)+'}')
stub+='else throw new java.io.IOException("Unexpected synthetic query");return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);}\n'
# need else-if between branches
stub=stub.replace('}if(query.equals','}else if(query.equals')
p.write_text(s.replace(needle,needle+stub))
p=src/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobCoverage068QA","read "+address);'
for u,h in zip(URLS,HTML):
 stub+='if(address.equals('+json.dumps(u)+'))return extractPage(address,'+json.dumps(h,ensure_ascii=False)+');'
stub+='throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(needle,needle+stub))
