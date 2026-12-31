"""Inject deterministic public boundary only in the disposable Android QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA PRICE ONLY" not in s
stub='''
        // QA PRICE ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobPriceQA","search "+query);
            String[] urls;
            if(query.equals("Silnik Alfa cena koszt"))urls=new String[]{"https://example.com/alfa","https://example.net/alfa"};
            else if(query.equals("Silnik Beta cena koszt"))urls=new String[]{"https://example.com/beta","https://example.net/beta"};
            else throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","Unverified 9999 PLN monthly"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA PRICE ONLY" not in s
stub='''
        // QA PRICE ONLY
        if(address.matches("https://example[.](?:com|net)/(?:alfa|beta)")){
            android.util.Log.i("BobPriceQA","read "+address);
            String body=address.endsWith("/alfa")?(address.contains(".com/")?"Silnik Alfa price is 12.49 PLN per month for this fictional program.":"Silnik Alfa price is 12,49 PLN monthly in this synthetic example."):(address.contains(".com/")?"Silnik Beta price is 12.49 PLN monthly in this synthetic example.":"Silnik Beta price is 19.99 PLN per month in this synthetic example.");
            return extractPage(address,"<title>Synthetic QA</title><p>"+body+"</p>");
        }
'''
p.write_text(s.replace(needle,needle+stub))
