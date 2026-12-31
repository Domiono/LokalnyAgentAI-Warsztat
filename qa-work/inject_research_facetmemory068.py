"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA FACETMEMORY068 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobFacetMemory068QA","search "+query);
  String url;
  if(query.equals("silnik Epsilon"))url="https://example.com/epsilon";
  else if(query.equals("silnik Epsilon eksportem svg"))url="https://example.org/epsilon-export";
  else throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray().put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA FACETMEMORY068 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobFacetMemory068QA","read "+address);
  if(address.equals("https://example.com/epsilon"))return extractPage(address,"<title>Synthetic QA</title><p>Silnik Epsilon służy do fikcyjnego testowania modułów renderowania.</p><p>Silnik Epsilon licencja w przykładzie testowym jest określona jako MIT.</p>");
  if(address.equals("https://example.org/epsilon-export"))return extractPage(address,"<title>Synthetic QA</title><p>Silnik Epsilon eksportem SVG zajmuje się fikcyjny moduł testowy.</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
