"""QA-only synthetic public search boundary; not for production packaging."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA SOURCE REJECTION ONLY" not in s
stub='''
        // QA SOURCE REJECTION ONLY
        if(query.equals("Silnik Omega format animacji QXZ")||query.equals("Silnik Sigma format animacji QXZ")){
            android.util.Log.i("BobReject069QA","search "+query);
            JSONArray links=new JSONArray();
            for(String u:new String[]{"https://example.com/public-rejection/manual","https://example.org/public-rejection/article"})
                links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED_SNIPPET"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA SOURCE REJECTION ONLY" not in s
stub='''
        // QA SOURCE REJECTION ONLY
        if(address.equals("https://example.com/public-rejection/manual")||address.equals("https://example.org/public-rejection/article")){
            android.util.Log.i("BobReject069QA","read "+address);
            String body=address.endsWith("/manual")?"Silnik Omega obsluguje format animacji QXZ. Silnik Sigma obsluguje format animacji QXZ.":"Silnik Omega nie obsluguje format animacji QXZ. Silnik Sigma nie obsluguje format animacji QXZ.";
            return extractPage(address,"<title>Synthetic QA</title><p>"+body+"</p>");
        }
'''
p.write_text(s.replace(needle,needle+stub))
