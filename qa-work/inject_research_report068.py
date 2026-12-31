"""Disposable actual public capture boundary for local report TXT."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
from research_report_fixture068 import *
src=root/"bob-android/src/pl/localagent/ai"
p=src/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobReport068QA","search "+query);if(!query.equals('+json.dumps(QUERY)+'))throw new java.io.IOException("Unexpected synthetic query");JSONArray links=new JSONArray();'+''.join('links.put(new JSONObject().put("url",'+json.dumps(u)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));' for u in URLS)+'return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);}\n'
p.write_text(s.replace(needle,needle+stub))
p=src/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobReport068QA","read "+address);'
for i,u in enumerate(URLS):
 body=('<p>'+INTRO[i]+'</p><p>'+NUM[i]+'</p>') if i<2 else '<p>'+PRIVATE+'</p>'
 h='<head><meta property="article:published_time" content="'+DATES[i]+'"></head><body>'+body+'<p hidden>UNVERIFIED SECRET 99 kg</p></body>'
 stub+='if(address.equals('+json.dumps(u)+'))return extractPage(address,'+json.dumps(h,ensure_ascii=False)+');'
stub+='throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(needle,needle+stub))
