"""Inject deterministic public boundary only in the disposable emulator QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA PAIR FOLLOW ONLY" not in s
stub='''
        // QA PAIR FOLLOW ONLY
        if(System.nanoTime()!=0){
            String path=query.equals("Silnik Alfa license")?"/a":query.equals("Silnik Beta license")?"/b":query.equals("Silnik Alfa price")?"/c":query.equals("Silnik Alfa system requirements")?"/e":query.equals("Silnik Beta system requirements")?"/f":null;
            if(query.equals("Silnik Beta price"))return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",new JSONArray());
            if(path==null)throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray().put(new JSONObject().put("url","https://example.org"+path).put("label","Synthetic QA").put("snippet","STALE"));
            if(path.equals("/b"))links.put(new JSONObject().put("url","https://example.net/d").put("label","Decoy").put("snippet","STALE"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA PAIR FOLLOW ONLY" not in s
stub='''
        // QA PAIR FOLLOW ONLY
        if(address.matches("https://example[.]org/[abcef]")||address.equals("https://example.net/d")){
            String body=address.endsWith("/a")?"Silnik Alfa license MIT permits the example program for testing and modification.":address.endsWith("/b")?"Silnik Beta license Apache permits distribution subject to the synthetic terms.":address.endsWith("/c")?"Silnik Alfa price is 150 units in this synthetic example.":address.endsWith("/e")?"Silnik Alfa system requirements include 4 GB RAM in the synthetic example.":address.endsWith("/f")?"Silnik Beta system requirements include 6 GB RAM in the synthetic example.":"Silnik Delta license is unrelated to the requested product and is a decoy.";
            return extractPage(address,"<title>Synthetic QA</title><p>"+body+"</p>");
        }
'''
p.write_text(s.replace(needle,needle+stub))
