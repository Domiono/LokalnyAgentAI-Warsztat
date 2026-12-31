import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
import research_jsondoc_fixture069 as f
src=root/"bob-android/src/pl/localagent/ai";q=lambda x:json.dumps(x,ensure_ascii=False)
p=src/"PublicSearch.java";s=p.read_text();n="    static JSONObject search(String query)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobJSONDoc069QA","search "+query);if(!query.equals('+q(f.QUERY)+'))throw new java.io.IOException("Unexpected synthetic query");JSONArray links=new JSONArray();links.put(new JSONObject().put("url",'+q(f.URL)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);}\n'
p.write_text(s.replace(n,n+stub))
p=src/"PublicWeb.java";s=p.read_text();n="    static Page readPage(String address)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobJSONDoc069QA","read "+address);if(address.equals('+q(f.URL)+'))return extractPage(address,'+q(f.HTML)+');'
for u,raw in ((f.DOC_URL,f.DATA),(f.BAD_URL,f.BAD_DATA)):
 stub+='if(address.equals('+q(u)+'))return extractDocument(address,'+q(raw)+'.getBytes(java.nio.charset.StandardCharsets.UTF_8),"application/json");'
stub+='throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(n,n+stub))
