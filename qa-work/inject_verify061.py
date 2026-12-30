"""Inject synthetic network-boundary fixtures only into disposable QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text()
needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA VERIFY ONLY" not in s
stub='''    private static int qaVerifySearches=0;
'''+needle+'''
        // QA VERIFY ONLY
        if(!query.equals("fotosynteza"))throw new java.io.IOException("Unexpected synthetic topic");
        int call=++qaVerifySearches;
        if(call>2)throw new java.io.IOException("Synthetic outage");
        JSONArray links=new JSONArray();
        for(String path:call==1?new String[]{"/a","/b"}:new String[]{"/c"}){
            String url=(path.equals("/b")?"https://example.net":"https://example.org")+path;
            links.put(new JSONObject().put("url",url).put("label","Fotosynteza").put("snippet","STALE"));
        }
        return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
'''
# Java rejects unreachable code after an unconditional return: wrap runtime condition.
stub=stub.replace('        if(!query.equals','        if(System.nanoTime()!=0){\n        if(!query.equals')+'        }\n'
p.write_text(s.replace(needle,stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA VERIFY ONLY" not in s
stub='''        // QA VERIFY ONLY
        if(address.matches("https://example[.](org|net)/[abc]")){
            String body=address.endsWith("/c")?"Fotosynteza nowy odczyt potwierdza rzeczywista zawartosc strony.":"Fotosynteza przeksztalca energie swiatla na energie chemiczna.";
            return extractPage(address,"<title>Fotosynteza</title><p>"+body+"</p>");
        }
'''
p.write_text(s.replace(needle,needle+"\n"+stub))
