"""Inject deterministic public boundary only in the disposable emulator QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA CRASH RESEARCH ONLY" not in s
stub='''
        // QA CRASH RESEARCH ONLY
        if(System.nanoTime()!=0){
            String path=query.equals("native crash debugging SIGSEGV SIGABRT")?"/a":query.equals("graphics device lost VK_ERROR_DEVICE_LOST")?"/b":null;
            if(path==null)throw new java.io.IOException("Unexpected synthetic topic");
            JSONArray links=new JSONArray().put(new JSONObject().put("url","https://example.org"+path).put("label","Synthetic QA").put("snippet","STALE"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA CRASH RESEARCH ONLY" not in s
stub='''
        // QA CRASH RESEARCH ONLY
        if(address.matches("https://example[.]org/[ab]")){
            String body=address.endsWith("/a")?"The SIGSEGV marker signals a native crash in this synthetic diagnostic example.":"VK_ERROR_DEVICE_LOST is an example of a graphics device loss marker.";
            return extractPage(address,"<title>Synthetic QA</title><p>"+body+"</p>");
        }
'''
p.write_text(s.replace(needle,needle+stub))
