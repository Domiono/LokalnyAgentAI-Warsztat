"""Synthetic initial public read only; later audit has no fetch."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA CONFLICTS066 ONLY" not in s
stub=r'''
 // QA CONFLICTS066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobConflicts066QA","search "+query);
  if(!query.equals("Silnik Gamma format XYZ"))throw new java.io.IOException("Unexpected synthetic query "+query);
  JSONArray links=new JSONArray();for(String u:new String[]{"https://example.org/a","https://example.net/b","https://example.com/c"})links.put(new JSONObject().put("url",u).put("label",query).put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA CONFLICTS066 ONLY" not in s
stub=r'''
 // QA CONFLICTS066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobConflicts066QA","read "+address);
  String[] urls={"https://example.org/a","https://example.net/b","https://example.com/c"};
  String[] rows={"Silnik Gamma obsługuje format XYZ.","Silnik Gamma nie obsługuje formatu XYZ.","Silnik Gamma może obsługiwać format XYZ w wybranych przypadkach."};
  for(int i=0;i<urls.length;i++)if(address.equals(urls[i]))return extractPage(address,"<head><title>Synthetic QA</title><meta property=\"article:published_time\" content=\"2026-03-0"+(i+1)+"\"></head><body><p hidden>Silnik Gamma obsługuje format XYZ UNVERIFIED 9999</p><p>"+rows[i]+"</p></body>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
