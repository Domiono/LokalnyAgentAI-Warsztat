"""Inject deterministic public boundary only in the disposable Android QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA ADAPTIVE ONLY" not in s
stub='''
        // QA ADAPTIVE ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobAdaptiveQA","search "+query);
            String[] urls;
            if(query.equals("Silnik Alfa cena koszt"))urls=new String[]{"https://example.org/decoy"};
            else if(query.equals("Silnik Alfa pricing cost"))urls=new String[]{"https://example.org/decoy","https://example.com/price","https://example.net/pricing"};
            else throw new java.io.IOException("Unexpected synthetic topic "+query);
            JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","Silnik Alfa price 9999 units (UNVERIFIED)"));
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA ADAPTIVE ONLY" not in s
stub='''
        // QA ADAPTIVE ONLY
        if(address.matches("https://example[.](?:org/decoy|com/price|net/pricing)")){
            android.util.Log.i("BobAdaptiveQA","read "+address);
            String body=address.endsWith("/decoy")?"Silnik Alfa is an imaginary program described for examples and does not contain financial details.":address.endsWith("/price")?"Silnik Alfa price is 150 units for this fictional program in the example.":"Silnik Alfa pricing is documented as 150 units in this synthetic example.";
            return extractPage(address,"<title>Synthetic QA</title><p>"+body+"</p>");
        }
'''
p.write_text(s.replace(needle,needle+stub))
