"""Only disposable emulator QA: exact two public queries, fail closed for everything else."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
import identity_native069_fixture as f
src=root/"bob-android/src/pl/localagent/ai";q=lambda x:json.dumps(x,ensure_ascii=False)
p=src/"PublicSearch.java";s=p.read_text();n="    static JSONObject search(String query)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobIdentityNative069","search "+query);JSONArray links=new JSONArray();'+''.join('if(query.equals('+q(query)+')){'+''.join('links.put(new JSONObject().put("url",'+q(u)+').put("label","Synthetic QA").put("snippet","UNVERIFIED_SNIPPET"));' for u in urls)+'return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);}' for query,urls in zip(f.QUERIES,[f.URLS,f.URLS2]))+'throw new java.io.IOException("Unexpected synthetic topic");}\n'
p.write_text(s.replace(n,n+stub))
p=src/"PublicWeb.java";s=p.read_text();n="    static Page readPage(String address)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobIdentityNative069","read "+address);'+''.join('if(address.equals('+q(u)+'))return extractPage(address,'+q(f.html(u))+');' for u in f.READS)+'throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(n,n+stub))
