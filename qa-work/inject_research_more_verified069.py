import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
import research_more_verified_fixture069 as f
src=root/"bob-android/src/pl/localagent/ai";q=lambda x:json.dumps(x,ensure_ascii=False)
p=src/"PublicSearch.java";s=p.read_text();n="    static JSONObject search(String query)throws Exception{";assert s.count(n)==1
# Static synthetic round counter; exact query only, each search returns known and new candidates.
s=s.replace("final class PublicSearch {","final class PublicSearch {\n static int qaMoreVerifiedRound=0;",1)
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobMoreVerified069QA","search "+query);if(!query.equals('+q(f.QUERY)+'))throw new java.io.IOException("Unexpected synthetic query");int round=qaMoreVerifiedRound++;if(round>2)throw new java.io.IOException("Unexpected synthetic round");JSONArray links=new JSONArray();'+''.join('if(round>='+str(i)+')links.put(new JSONObject().put("url",'+q(u)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 99 kg"));' for i,u in enumerate(f.URLS))+'return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);}\n'
p.write_text(s.replace(n,n+stub))
p=src/"PublicWeb.java";s=p.read_text();n="    static Page readPage(String address)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobMoreVerified069QA","read "+address);'+''.join('if(address.equals('+q(u)+'))return extractPage(address,'+q(f.html(i))+');' for i,u in enumerate(f.URLS))+'throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(n,n+stub))
