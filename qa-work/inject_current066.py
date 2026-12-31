"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA CURRENT066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobCurrent066QA","search "+query);
  String[] urls;
  if(query.equals("porcie gdynia aktualnosci"))urls=new String[]{"https://example.com/port","https://example.org/port"};
  else if(query.equals("program orlik dziala aktualny stan"))urls=new String[]{"https://example.net/program"};
  else throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray();for(String u:urls)links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA CURRENT066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobCurrent066QA","read "+address);
  String[] urls={"https://example.com/port","https://example.org/port","https://example.net/program"};
  String[] bodies={"W porcie Gdynia trwa organizacja przykładowego wydarzenia testowego.","W porcie Gdynia działa odrębna przykładowa usługa dla testu.","Program Orlik działa w fikcyjnym przykładzie testowym."};
  for(int i=0;i<urls.length;i++)if(address.equals(urls[i]))return extractPage(address,"<head><title>Synthetic QA</title>"+(i==0?"<meta property=\"article:published_time\" content=\"2020-05-01\">":"")+"</head><body><p>"+bodies[i]+"</p></body>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
