import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
import research_pricecontext_fixture069 as f
src=root/"bob-android/src/pl/localagent/ai";q=lambda x:json.dumps(x,ensure_ascii=False)
p=src/"PublicSearch.java";s=p.read_text();n="    static JSONObject search(String query)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobPriceContext069QA","search "+query);JSONArray links=new JSONArray();switch(query){'+''.join('case '+q(k)+':'+''.join('links.put(new JSONObject().put("url",'+q(u)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 9999 PLN monthly"));' for u in us)+'break;' for k,us in zip(f.QUERIES,[f.URLS[:2],f.URLS[2:]]))+'default:throw new java.io.IOException("Unexpected synthetic query");}return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);}\n'
p.write_text(s.replace(n,n+stub))
p=src/"PublicWeb.java";s=p.read_text();n="    static Page readPage(String address)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobPriceContext069QA","read "+address);'+''.join('if(address.equals('+q(u)+'))return extractPage(address,'+q(f.html(i))+');' for i,u in enumerate(f.URLS))+'throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(n,n+stub))
