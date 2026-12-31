"""Inject deterministic public boundary only in the disposable emulator QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA PAIR ONLY" not in s
stub='''
        // QA PAIR ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobPairRamQA","search "+query);
            String path=query.equals("Silnik Alfa system requirements")?"/a":query.equals("Silnik Beta system requirements")?"/b":null;
            if(path==null)throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray().put(new JSONObject().put("url","https://example.org"+path).put("label","Synthetic QA").put("snippet","STALE"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA PAIR ONLY" not in s
stub='''
        // QA PAIR ONLY
        if(address.matches("https://example[.]org/[ab]")){
            android.util.Log.i("BobPairRamQA","read "+address);
            String body=address.endsWith("/a")?"Silnik Alfa system requirements: minimum RAM: 4 GB for the synthetic program.":"Silnik Beta system requirements: minimum RAM: 8 GB for the synthetic program.";
            return extractPage(address,"<title>Synthetic QA</title><p>"+body+"</p>");
        }
'''
p.write_text(s.replace(needle,needle+stub))
