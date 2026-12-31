import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
import research_more_scope_fixture069 as f
src=root/"bob-android/src/pl/localagent/ai";q=lambda x:json.dumps(x,ensure_ascii=False)
p=src/"PublicSearch.java";s=p.read_text();n="    static JSONObject search(String query)throws Exception{";assert s.count(n)==1
def results(urls,provider):
 return 'JSONArray links=new JSONArray();'+''.join('links.put(new JSONObject().put("url",'+q(u)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 99 kg"));' for u in urls)+'return new JSONObject().put("query",query).put("provider",'+q(provider)+').put("links",links);'
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobMoreScope069QA","search "+query);if(!query.equals('+q(f.QUERY)+'))throw new java.io.IOException("Unexpected synthetic query");'+results([f.GENERAL],"Synthetic QA")+'}\n';s=s.replace(n,n+stub)
n="    static JSONObject specialized(String scope,String query)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobMoreScope069QA","specialized "+scope+" "+query);if(!scope.equals("wiki")||!query.equals('+q(f.QUERY)+'))throw new java.io.IOException("Unexpected synthetic query");'+results([f.URLS[0],f.TRAP,f.URLS[1],f.DECOY],"Wyniki tylko z polskiej Wikipedii")+'}\n';p.write_text(s.replace(n,n+stub))
p=src/"PublicWeb.java";s=p.read_text();n="    static Page readPage(String address)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobMoreScope069QA","read "+address);'
for u in [f.GENERAL]+f.URLS+[f.DECOY]:
 h="<p>This is fictional unrelated material, not the requested body.</p>" if u==f.DECOY else "<p>Masa silnika Vega wynosi "+("5" if u==f.URLS[1] else "7")+" kg w fikcyjnym przykładzie testowym.</p>"
 stub+='if(address.equals('+q(u)+'))return extractPage(address,'+q(h)+');'
stub+='throw new java.io.IOException("Unexpected synthetic address");}\n';p.write_text(s.replace(n,n+stub))
