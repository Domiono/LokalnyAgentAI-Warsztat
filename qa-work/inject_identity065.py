"""Inject deterministic public boundary only in the disposable Android QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA IDENTITY ONLY" not in s
stub=r'''
        // QA IDENTITY ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobIdentityQA","search "+query);
            String[] urls;
            if(query.equals("Silnik Delta"))urls=new String[]{"https://example.com/article","https://example.org/copy","https://example.net/another"};
            else throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","SECRET_SNIPPET Silnik Alfa eksport terenu"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA IDENTITY ONLY" not in s
stub=r'''
        // QA IDENTITY ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobIdentityQA","read "+address);
            String html;
            if(address.equals("https://example.com/article"))html="<html><head><title>Synthetic QA</title><link rel=\"canonical\" href=\"https://example.edu/original\"><meta property=\"og:site_name\" content=\"Gamma Media\"></head><body><p>Silnik Delta posiada długi tekst testowy o publicznym urządzeniu.</p></body></html>";
            else if(address.equals("https://example.org/copy"))html="<html><head><title>Synthetic QA</title><link rel=\"canonical\" href=\"https://example.edu/original\"><meta property=\"og:site_name\" content=\"Gamma Media\"></head><body><p>Silnik Delta występuje w syntetycznym artykule przeznaczonym do testów.</p></body></html>";
            else if(address.equals("https://example.net/another"))html="<html><head><title>Synthetic QA</title><link rel=\"canonical\" href=\"/another\"><link rel=\"canonical\" href=\"/different\"><meta property=\"og:site_name\" content=\"Inny serwis\"></head><body><p>Silnik Delta jest przykładowym programem opisanym przez trzeci serwis.</p></body></html>";
            else throw new java.io.IOException("Unexpected synthetic address "+address);
            return extractPage(address,html);
        }
'''
p.write_text(s.replace(needle,needle+stub))
