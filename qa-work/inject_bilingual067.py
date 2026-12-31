"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
s=s.replace(needle,needle+r'''
 // QA BILINGUAL067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobBilingual067QA","search "+query);
  if(!query.equals("GammaRT sledzenie promieni"))throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray().put(new JSONObject().put("url","https://example.com/bilingualweak").put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Publiczne wyniki DuckDuckGo (HTML, bez logowania)").put("links",links);
 }
''')
needle="    static JSONObject general(String query)throws Exception{"
assert s.count(needle)==1
s=s.replace(needle,needle+r'''
 // QA BILINGUAL067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobBilingual067QA","focus "+query);
  if(!query.equals("GammaRT ray tracing"))throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray();for(String u:new String[]{"https://example.com/bilingualweak","https://example.org/ray","https://example.net/ray"})links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Publiczne wyniki DuckDuckGo (HTML, bez logowania)").put("links",links);
 }
''')
p.write_text(s)
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA BILINGUAL067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobBilingual067QA","read "+address);
  String[] urls={"https://example.com/bilingualweak","https://example.org/ray","https://example.net/ray"};
  String[] rows={"GammaRT to fikcyjny przykładowy moduł testowy o innej funkcji.","GammaRT ray tracing uses a fictional rendering example for this test.","GammaRT ray tracing is described in an independent synthetic test paragraph."};
  for(int i=0;i<urls.length;i++)if(address.equals(urls[i]))return extractPage(address,"<title>Synthetic QA</title><p>"+rows[i]+"</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
