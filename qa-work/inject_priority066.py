"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA PRIORITY066 ONLY" not in s
stub=r'''
 // QA PRIORITY066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobPriority066QA","search "+query);
  if(!query.equals("filtracja wody pitnej"))throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray();
  for(String u:new String[]{"https://example.com/a","https://example.org/b","https://example.net/c","https://example.edu/d","https://example.io/e"})links.put(new JSONObject().put("url",u).put("label",query).put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA PRIORITY066 ONLY" not in s
stub=r'''
 // QA PRIORITY066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobPriority066QA","read "+address);
  String[] urls={"https://example.com/a","https://example.org/b","https://example.net/c","https://example.edu/d","https://example.io/e"};
  String[] rows={"Filtracja przemysłowa wody technicznej służy wyłącznie procesom technologicznym.","Wody powierzchniowe mogą być źródłem surowców przy produkcji przemysłowej.","Wykonano filtracja powietrza w laboratorium na potrzeby osobnego badania.","Filtracja wody pitnej usuwa zawiesiny na odpowiednich warstwach filtracyjnych.","Filtracja wody pitnej wymaga regularnego sprawdzania stanu wkładu filtracyjnego."};
  for(int i=0;i<urls.length;i++)if(address.equals(urls[i]))return extractPage(address,"<title>filtracja wody pitnej</title><p hidden>Filtracja wody pitnej UNVERIFIED 9999</p><p>"+rows[i]+"</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
