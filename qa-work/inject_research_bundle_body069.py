import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
import research_bundle_body_fixture069 as f
src=root/"bob-android/src/pl/localagent/ai";q=lambda x:json.dumps(x,ensure_ascii=False)
p=src/"PublicSearch.java";s=p.read_text();n="    static JSONObject search(String query)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobBundleBody069QA","search "+query);int i=bundleBody069QA.getAndIncrement();if(i>1||!query.equals('+q(f.QUERY)+'))throw new java.io.IOException("Unexpected synthetic query");String[] urls=i==0?new String[]{'+','.join(q(u) for u in f.URLS[:2])+'}:new String[]{'+','.join(q(u) for u in f.URLS)+'};JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","UNVERIFIED 99 kg"));return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);}\n'
p.write_text(s.replace(n,'    private static final java.util.concurrent.atomic.AtomicInteger bundleBody069QA=new java.util.concurrent.atomic.AtomicInteger();\n'+n+stub))
p=src/"PublicWeb.java";s=p.read_text();n="    static Page readPage(String address)throws Exception{";assert s.count(n)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobBundleBody069QA","read "+address);'+''.join('if(address.equals('+q(u)+'))return extractPage(address,'+q(f.html(i))+');' for i,u in enumerate(f.URLS))+'throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(n,n+stub))
