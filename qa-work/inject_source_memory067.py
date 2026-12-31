"""Test-only boundary for actual UI; leaves unrelated synthetic cases to their own handlers."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA SOURCE MEMORY ONLY" not in s
stub='''
        // QA SOURCE MEMORY ONLY
        if(query.equals("Silnik Omega obsluguje format animacji QXZ")||query.equals("Silnik Omega format animacji QXZ")){
            android.util.Log.i("BobSourceMemoryQA","search "+query);
            JSONArray links=new JSONArray();
            links.put(new JSONObject().put("url","https://example.com/public-memory/manual").put("label","Synthetic QA").put("snippet","UNVERIFIED_SNIPPET"));
            if(query.equals("Silnik Omega format animacji QXZ"))links.put(new JSONObject().put("url","https://example.org/public-memory/article").put("label","Synthetic QA").put("snippet","UNVERIFIED_SNIPPET"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA SOURCE MEMORY ONLY" not in s
stub='''
        // QA SOURCE MEMORY ONLY
        if(address.equals("https://example.com/public-memory/manual")||address.equals("https://example.org/public-memory/article")){
            android.util.Log.i("BobSourceMemoryQA","read "+address);
            String body;
            if(address.endsWith("/manual")){
                int count=++sourceMemoryQACount067;
                if(count>=3)throw new java.io.IOException("Synthetic unavailable");
                body=count==1?"Silnik Omega obsługuje format animacji QXZ.":"Silnik Omega opublikował nowy poradnik dotyczący innych formatów.";
            }else body="Silnik Omega nie obsługuje format animacji QXZ.";
            return extractPage(address,"<title>Synthetic QA</title><p>"+body+"</p>");
        }
'''
p.write_text(s.replace(needle,"    private static int sourceMemoryQACount067=0;\n"+needle+stub))
