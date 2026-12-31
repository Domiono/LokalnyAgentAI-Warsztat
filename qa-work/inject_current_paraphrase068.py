"""Disposable deterministic current public source fixtures."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
from current_paraphrase_fixture068 import *
src=root/"bob-android/src/pl/localagent/ai"
p=src/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobCurrentParaphrase068QA","search "+query);JSONArray links=new JSONArray();'
for q,urls in [(SEARCHES[0],URLS[:2]),(SEARCHES[1],URLS[2:3]),(SEARCHES[2],URLS[3:])]:
 stub+=('if(query.equals('+json.dumps(q)+')){'+''.join('links.put(new JSONObject().put("url",'+json.dumps(u)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));' for u in urls)+'}')
stub+='else throw new java.io.IOException("Synthetic unavailable or unexpected query");return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);}\n'
stub=stub.replace('}if(query.equals','}else if(query.equals')
p.write_text(s.replace(needle,needle+stub))
p=src/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobCurrentParaphrase068QA","read "+address);'
for i,u in enumerate(URLS):
 h='<head><meta property="article:published_time" content="'+DATE[i]+'"></head><body><p>'+BODY[i]+'</p></body>'
 stub+='if(address.equals('+json.dumps(u)+'))return extractPage(address,'+json.dumps(h,ensure_ascii=False)+');'
stub+='throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(needle,needle+stub))
