"""Inject deterministic public boundary only in the disposable Android QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA SOURCEDATES ONLY" not in s
stub=r'''
        // QA SOURCEDATES ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobSourceDatesQA","search "+query);
            String[] urls;
            if(query.equals("Silnik Beta"))urls=new String[]{"https://example.com/manual","https://example.org/article"};
            else throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","SECRET_SNIPPET Silnik Alfa eksport terenu"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA SOURCEDATES ONLY" not in s
stub=r'''
        // QA SOURCEDATES ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobSourceDatesQA","read "+address);
            String html;
            if(address.equals("https://example.com/manual"))html="<html><head><title>Synthetic QA</title><meta property=\"article:published_time\" content=\"2026-03-01T22:30:45+01:00\"><meta name=\"dateModified\" content=\"2026-04-02\"></head><body><p>Silnik Beta posiada przykładową dokumentację w publicznym serwisie testowym.</p><meta property=\"article:published_time\" content=\"2030-01-01\"></body></html>";
            else if(address.equals("https://example.org/article"))html="<html><head><title>Synthetic QA</title><meta property=\"article:published_time\" content=\"2026-01-01\"><meta itemprop=\"datePublished\" content=\"2026-01-02\"><meta name=\"dateModified\" content=\"2026-02-31\"></head><body><p>Silnik Beta jest programem opisanym w długim artykule testowym.</p></body></html>";
            else throw new java.io.IOException("Unexpected synthetic address "+address);
            return extractPage(address,html);
        }
'''
p.write_text(s.replace(needle,needle+stub))
