"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA LINKFACET067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobLinkFacet067QA","search "+query);
  if(!query.equals("silnik Omega"))throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray().put(new JSONObject().put("url","https://example.com/omega").put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA LINKFACET067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobLinkFacet067QA","read "+address);
  if(address.equals("https://example.com/omega"))return extractPage(address,"<title>Synthetic QA</title><p>Silnik Omega służy wyłącznie do fikcyjnego testowania modułów renderowania.</p><a href=\"/license\">Licencja</a><a href=\"/konto\">Licencja</a><a href=\"https://example.org/license\">Licencja</a><a href=\"/license.pdf\">Licencja PDF</a>");
  if(address.equals("https://example.com/license"))return extractPage(address,"<title>Synthetic QA</title><p>Silnik Omega licencja w tym fikcyjnym przykładzie jest określona jako MIT.</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
