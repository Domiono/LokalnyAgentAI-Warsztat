import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
import research_refresh_set_fixture069 as f
src=root/"bob-android/src/pl/localagent/ai";q=lambda x:json.dumps(x,ensure_ascii=False)
p=src/"PublicSearch.java";s=p.read_text();n="    static JSONObject search(String query)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobRefreshSet069QA","search "+query);if(!query.equals('+q(f.QUERY)+'))throw new java.io.IOException("Unexpected synthetic query");JSONArray links=new JSONArray();'+''.join('links.put(new JSONObject().put("url",'+q(u)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));' for u in f.URLS)+'return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);}\n'
p.write_text(s.replace(n,n+stub))
p=src/"PublicWeb.java";s=p.read_text();n="    static Page readPage(String address)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobRefreshSet069QA","read "+address);if(address.equals('+q(f.URLS[0])+'))return extractPage(address,'+q(f.html(0,0))+');if(address.equals('+q(f.URLS[1])+')){int i=refreshSet069QA.getAndIncrement();if(i>2)throw new java.io.IOException("Unexpected extra read");return extractPage(address,i==0?'+q(f.html(1,0))+':i==1?'+q(f.html(1,1))+':'+q(f.html(1,2))+');}throw new java.io.IOException("Unexpected synthetic address");}\n'
s=s.replace(n,'    private static final java.util.concurrent.atomic.AtomicInteger refreshSet069QA=new java.util.concurrent.atomic.AtomicInteger();\n'+n+stub);p.write_text(s)
