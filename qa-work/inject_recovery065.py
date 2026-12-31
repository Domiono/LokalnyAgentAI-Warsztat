"""Inject deterministic boundaries only in disposable Android UI QA."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text()
needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA RECOVERY ONLY" not in s
stub=r'''
        // QA RECOVERY ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobRecoveryQA","search "+query);
            if(!query.equals("fikcyjny metal gamma"))throw new java.io.IOException("Unexpected query "+query);
            JSONArray links=new JSONArray().put(new JSONObject().put("url","https://example.com/decoy").put("label","Synthetic QA").put("snippet","fikcyjny metal gamma"));
            return new JSONObject().put("query",query).put("provider","Publiczne wyniki DuckDuckGo (HTML, bez logowania)").put("links",links);
        }
'''
s=s.replace(needle,needle+stub)
needle="    static JSONObject specialized(String scope,String query)throws Exception{"
assert s.count(needle)==1
stub=r'''
        if(System.nanoTime()!=0){
            android.util.Log.i("BobRecoveryQA","specialized "+scope+" "+query);
            if(!scope.equals("wiki")||!query.equals("fikcyjny metal gamma"))throw new java.io.IOException("Unexpected secondary query "+query);
            JSONArray links=new JSONArray();
            for(String u:new String[]{"https://example.com/decoy","https://pl.wikipedia.org/wiki/Gamma"})links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED_SNIPPET"));
            return new JSONObject().put("query",query).put("provider","Wyniki tylko z polskiej Wikipedii").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA RECOVERY ONLY" not in s
stub=r'''
        // QA RECOVERY ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobRecoveryQA","read "+address);
            String html;
            if(address.equals("https://example.com/decoy"))html="<title>Synthetic QA</title><p>To nie jest informacja na temat poszukiwanej substancji.</p>";
            else if(address.equals("https://pl.wikipedia.org/wiki/Gamma"))html="<title>Synthetic QA</title><p>Fikcyjny metal Gamma to przykładowa substancja wymyślona wyłącznie do testu.</p>";
            else throw new java.io.IOException("Unexpected synthetic address "+address);
            return extractPage(address,html);
        }
'''
p.write_text(s.replace(needle,needle+stub))
