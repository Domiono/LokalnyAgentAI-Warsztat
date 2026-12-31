"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA MEASURE067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobMeasure067QA","search "+query);
  String url;
  if(query.equals("Urzadzenie Alfa masy"))url="https://example.com/alfa";
  else if(query.equals("Urzadzenie Beta masy"))url="https://example.org/beta";
  else throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray().put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA MEASURE067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobMeasure067QA","read "+address);
  if(address.equals("https://example.com/alfa"))return extractPage(address,"<title>Synthetic QA</title><p>Urządzenie Alfa: wartość masy wynosi 7,5 kg w fikcyjnym przykładzie testowym.</p>");
  if(address.equals("https://example.org/beta"))return extractPage(address,"<title>Synthetic QA</title><p>Urządzenie Beta: wartość masy wynosi 4 kg w fikcyjnym przykładzie testowym.</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
