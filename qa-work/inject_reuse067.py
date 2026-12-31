"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA REUSE067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobReuse067QA","search "+query);
  String url;
  if(query.equals("silnik Gamma"))url="https://example.com/gamma";
  else if(query.equals("silnik Gamma eksportem svg"))url="https://example.org/export";
  else throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray().put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA REUSE067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobReuse067QA","read "+address);
  if(address.equals("https://example.com/gamma"))return extractPage(address,"<title>Synthetic QA</title><p>Silnik Gamma służy do fikcyjnego testowania modułów renderowania.</p><p>Silnik Gamma licencja w przykładzie testowym jest określona jako MIT.</p>");
  if(address.equals("https://example.org/export"))return extractPage(address,"<title>Synthetic QA</title><p>Silnik Gamma eksportem SVG zajmuje się fikcyjny moduł testowy.</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
