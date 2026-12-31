"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text()
needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA FOCUS066 ONLY" not in s
stub=r'''
 // QA FOCUS066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobFocus066QA","search "+query);
  if(!query.equals("filtracja dynamiczna membranowa"))throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray().put(new JSONObject().put("url","https://example.com/weak").put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Publiczne wyniki DuckDuckGo (HTML, bez logowania)").put("links",links);
 }
'''
s=s.replace(needle,needle+stub)
needle="    static JSONObject general(String query)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA FOCUS066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobFocus066QA","focus "+query);
  if(!query.equals("filtracja \"dynamiczna membranowa\""))throw new java.io.IOException("Unexpected refined query "+query);
  JSONArray links=new JSONArray();
  for(String u:new String[]{"https://example.com/weak","https://example.org/relevant","https://example.net/relevant"})links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Publiczne wyniki DuckDuckGo (HTML, bez logowania)").put("links",links);
 }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA FOCUS066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobFocus066QA","read "+address);
  String[] urls={"https://example.com/weak","https://example.org/relevant","https://example.net/relevant"};
  String[] rows={"Filtracja dynamiczna materiałów przemysłowych ma osobne zastosowania.","Filtracja dynamiczna membranowa rozdziela składniki roztworu w przykładzie testowym.","Filtracja dynamiczna membranowa wykorzystuje przepływ przy powierzchni w drugim przykładzie testowym."};
  for(int i=0;i<urls.length;i++)if(address.equals(urls[i]))return extractPage(address,"<title>Synthetic QA</title><p hidden>UNVERIFIED 9999</p><p>"+rows[i]+"</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
