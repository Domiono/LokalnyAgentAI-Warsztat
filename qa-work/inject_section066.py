"""Synthetic initial public read only; actual parser and section selection remain production."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA SECTION066 ONLY" not in s
stub=r'''
 // QA SECTION066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobSection066QA","search "+query);
  if(!query.equals("Silnik Gamma filtracja dynamiczna"))throw new java.io.IOException("Unexpected synthetic query "+query);
  JSONArray links=new JSONArray();for(String u:new String[]{"https://example.com/a","https://example.org/b","https://example.net/c","https://example.edu/d","https://example.io/e"})links.put(new JSONObject().put("url",u).put("label",query).put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA SECTION066 ONLY" not in s
stub=r'''
 // QA SECTION066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobSection066QA","read "+address);
  String[] urls={"https://example.com/a","https://example.org/b","https://example.net/c","https://example.edu/d","https://example.io/e"};
  String[] rows={"<title>Silnik Gamma</title><p>Filtracja dynamiczna odbywa się w dodatkowym etapie obliczeń.</p>","<main><section><h2>Silnik Gamma</h2></section><section><p>Filtracja dynamiczna odbywa się w innej sekcji, bez wskazania tematu.</p></section><h2 hidden>Silnik Gamma</h2><p>Inna filtracja dynamiczna ma niepotwierdzony temat.</p></main>","<main><section><h2>Silnik Gamma</h2><p>Filtracja dynamiczna odbywa się w osobnym etapie obliczeń.</p></section></main>","<p>Silnik Gamma: filtracja dynamiczna stanowi przykładowy proces testowy.</p>","<main><h2>Silnik Gamma</h2><p>Filtracja dynamiczna nie wymaga dodatkowego etapu obliczeń.</p></main>"};
  for(int i=0;i<urls.length;i++)if(address.equals(urls[i]))return extractPage(address,rows[i]);
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
