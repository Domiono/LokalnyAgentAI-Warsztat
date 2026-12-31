"""Inject deterministic public boundary only in the disposable Android QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA INVESTIGATION ONLY" not in s
stub='''
        // QA INVESTIGATION ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobInvestigationQA","search "+query);
            String[] urls;
            if(query.equals("Silnik Alfa cienie dynamiczne"))urls=new String[]{"https://example.com/manual","https://example.org/cienie"};
            else if(query.equals("Silnik Alfa animacje szkieletowe"))urls=new String[]{"https://example.com/manual","https://example.net/animacje"};
            else if(query.equals("Silnik Alfa eksport terenu"))urls=new String[]{"https://example.com/manual","https://example.edu/decoy"};
            else throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","SECRET_SNIPPET Silnik Alfa eksport terenu"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA INVESTIGATION ONLY" not in s
stub='''
        // QA INVESTIGATION ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobInvestigationQA","read "+address);
            String html;
            if(address.equals("https://example.com/manual"))html="<title>Synthetic QA</title><p>Silnik Alfa posiada cienie dynamiczne w przykładowym środowisku testowym.</p><p>Silnik Alfa obsługuje animacje szkieletowe według instrukcji testowej.</p>";
            else if(address.equals("https://example.org/cienie"))html="<title>Synthetic QA</title><p>Silnik Alfa pozwala włączyć cienie dynamiczne za pomocą panelu testowego.</p>";
            else if(address.equals("https://example.net/animacje"))html="<title>Synthetic QA</title><p>Silnik Alfa obsługuje animacje szkieletowe w przykładowym edytorze.</p>";
            else if(address.equals("https://example.edu/decoy"))html="<title>Synthetic QA</title><p>Silnik Alfa jest programem testowym i nie zawiera danych o eksporcie.</p>";
            else throw new java.io.IOException("Unexpected synthetic address "+address);
            return extractPage(address,html);
        }
'''
p.write_text(s.replace(needle,needle+stub))
