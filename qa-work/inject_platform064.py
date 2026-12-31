"""Inject deterministic public boundary only in the disposable Android QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA PLATFORM ONLY" not in s
stub='''
        // QA PLATFORM ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobPlatformQA","search "+query);
            String[] urls;
            if(query.equals("Silnik Alfa Android obsluga systemu"))urls=new String[]{"https://example.org/decoy"};
            else if(query.equals("Silnik Alfa Android supported platforms"))urls=new String[]{"https://example.org/decoy","https://example.com/android","https://example.net/android"};
            else if(query.equals("Silnik Alfa Windows obsluga systemu"))urls=new String[]{"https://example.com/windows","https://example.net/windows"};
            else throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","Silnik Alfa supports Android. UNVERIFIED"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA PLATFORM ONLY" not in s
stub='''
        // QA PLATFORM ONLY
        if(address.matches("https://example[.](?:org/decoy|(?:com|net)/(?:android|windows))")){
            android.util.Log.i("BobPlatformQA","read "+address);
            String body=address.endsWith("/decoy")?"The webpage about Silnik Alfa mentions Android but does not state that the program runs on this system.":address.endsWith("/android")?(address.contains(".com/")?"Silnik Alfa supports Android. Synthetic documentation also contains an unrelated example.":"Silnik Alfa is available on Android. Synthetic documentation describes a fictional product."):(address.contains(".com/")?"Silnik Alfa supports Windows. Synthetic documentation describes a fictional product.":"Silnik Alfa does not support Windows. Synthetic documentation describes a fictional product.");
            return extractPage(address,"<title>Synthetic QA</title><p>"+body+"</p>");
        }
'''
p.write_text(s.replace(needle,needle+stub))
