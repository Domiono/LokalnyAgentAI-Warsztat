"""Inject deterministic public boundary only in the disposable Android QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA CLAIM ONLY" not in s
stub='''
        // QA CLAIM ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobClaimQA","search "+query);
            String[] urls;
            if(query.equals("Silnik Alfa obsluguje format animacji XYZ"))urls=new String[]{"https://example.com/manual"};
            else if(query.equals("Silnik Alfa format animacji XYZ"))urls=new String[]{"https://example.com/manual","https://example.org/article"};
            else throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","SECRET_SNIPPET Silnik Alfa eksport terenu"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA CLAIM ONLY" not in s
stub='''
        // QA CLAIM ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobClaimQA","read "+address);
            String html;
            if(address.equals("https://example.com/manual"))html="<title>Synthetic QA</title><p>Silnik Alfa obsługuje format animacji XYZ.</p>";
            else if(address.equals("https://example.org/article"))html="<title>Synthetic QA</title><p>Silnik Alfa nie obsługuje format animacji XYZ.</p>";
            else throw new java.io.IOException("Unexpected synthetic address "+address);
            return extractPage(address,html);
        }
'''
p.write_text(s.replace(needle,needle+stub))
