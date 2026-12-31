"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA MIRRORS067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobMirrors067QA","search "+query);
  if(!query.equals("filtracja membranowa"))throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray();for(String u:new String[]{"https://example.com/a","https://example.org/b","https://example.net/c","https://example.edu/d","https://example.io/e"})links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA MIRRORS067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobMirrors067QA","read "+address);
  String[] urls={"https://example.com/a","https://example.org/b","https://example.net/c","https://example.edu/d","https://example.io/e"};
  String copy="Filtracja membranowa rozdziela składniki roztworu w przykładzie testowym.";
  String[] rows={copy,copy,copy,"Filtracja membranowa wykorzystuje różne materiały membran w drugim fikcyjnym przykładzie.","Filtracja membranowa ma określone wymagania dotyczące czyszczenia w trzecim fikcyjnym przykładzie."};
  for(int i=0;i<urls.length;i++)if(address.equals(urls[i]))return extractPage(address,"<title>Synthetic QA</title><p>"+rows[i]+"</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
