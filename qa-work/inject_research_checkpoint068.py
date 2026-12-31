"""Disposable deterministic read delay for actual Android cancellation."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
from research_checkpoint_fixture068 import *
src=root/"bob-android/src/pl/localagent/ai"
p=src/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobCheckpoint068QA","search "+query);if(!query.equals('+json.dumps(QUERY)+'))throw new java.io.IOException("Unexpected synthetic query");JSONArray links=new JSONArray();'+''.join('links.put(new JSONObject().put("url",'+json.dumps(u)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));' for u in URLS)+'return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);}\n'
p.write_text(s.replace(needle,needle+stub))
p=src/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobCheckpoint068QA","read "+address);if(address.equals('+json.dumps(URLS[0])+'))return extractPage(address,'+json.dumps("<p>"+BODY[0]+"</p>",ensure_ascii=False)+');if(address.equals('+json.dumps(URLS[1])+')){if(qaSigmaSecond068++==0){long until=System.nanoTime()+25_000_000_000L;while(System.nanoTime()<until){ResearchStop059.check();Thread.sleep(25);}throw new java.io.IOException("Stop did not arrive");}return extractPage(address,'+json.dumps("<p>"+BODY[1]+"</p>",ensure_ascii=False)+');}throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(needle,"    private static int qaSigmaSecond068=0;\n"+needle+stub))
