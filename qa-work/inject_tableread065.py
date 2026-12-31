"""Inject deterministic public boundary only in the disposable Android QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA TABLEREAD ONLY" not in s
stub='''
        // QA TABLEREAD ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobTableReadQA","search "+query);
            String[] urls;
            if(query.equals("Silnik Alfa wersja podstawowa pamiec"))urls=new String[]{"https://example.com/manual","https://example.edu/ambiguous","https://example.org/article"};
            else throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","SECRET_SNIPPET Silnik Alfa eksport terenu"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA TABLEREAD ONLY" not in s
stub='''
        // QA TABLEREAD ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobTableReadQA","read "+address);
            String html;
            if(address.equals("https://example.com/manual"))html="<title>Silnik Alfa</title><p>Silnik Alfa ma tabelę z przykładowymi danymi testowymi w pamięci.</p><table><tr><th>Wersja</th><th>Pamięć</th></tr><tr><td>Wersja podstawowa</td><td>16 GB</td></tr></table>";
            else if(address.equals("https://example.edu/ambiguous"))html="<title>Silnik Alfa</title><p>Silnik Alfa ma tabelę z przykładowymi danymi testowymi w pamięci.</p><table><tr><th>Wersja</th><th>Pamięć</th></tr><tr><td>Wersja podstawowa</td><td>32 GB</td></tr><tr><td>Wersja podstawowa</td><td>9999 GB</td></tr></table>";
            else if(address.equals("https://example.org/article"))html="<title>Silnik Alfa</title><p>Silnik Alfa ma tabelę z przykładowymi danymi testowymi w pamięci.</p><table><tr><th>Wersja</th><th>Pamięć</th></tr><tr><td>Wersja podstawowa</td><td>32 GB</td></tr></table>";
            else throw new java.io.IOException("Unexpected synthetic address "+address);
            return extractPage(address,html);
        }
'''
p.write_text(s.replace(needle,needle+stub))
