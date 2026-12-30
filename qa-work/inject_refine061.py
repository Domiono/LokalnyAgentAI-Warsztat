"""Inject deterministic public network boundary only into disposable QA checkout."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA REFINE ONLY" not in s
stub='''
        // QA REFINE ONLY
        if(System.nanoTime()!=0){
            String path=query.equals("kompostownik")?"/a":query.equals("kompostownik cena koszt")?"/b":query.equals("kompostownik wymiarami")?"/c":null;
            if(path==null)throw new java.io.IOException("Unexpected synthetic topic "+query);
            return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",new JSONArray().put(new JSONObject().put("url","https://example.org"+path).put("label","Kompostownik").put("snippet","STALE")));
        }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA REFINE ONLY" not in s
stub='''
        // QA REFINE ONLY
        if(address.matches("https://example[.]org/[abc]")){
            String body=address.endsWith("/b")?"Kompostownik cena koszt wynosi 150 zl w tym syntetycznym poradniku.":address.endsWith("/c")?"Kompostownik wymiary wynosza 60 cm szerokosci w tym poradniku.":"Kompostownik sluzy do przetwarzania resztek organicznych na kompost.";
            return extractPage(address,"<title>Kompostownik</title><p>"+body+"</p>");
        }
        if(address.equals("https://example.net/foreign"))throw new java.io.IOException("Foreign site forbidden");
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"SiteResearch055.java";s=p.read_text();needle="String domain=host(site);q=query(q);JSONArray links=new JSONArray();"
assert s.count(needle)==1 and "QA REFINE ONLY" not in s
stub='''
   // QA REFINE ONLY
   if(domain.equals("example.org")){
      String path=q.equals("kompostownik")?"/a":q.equals("kompostownik cena koszt")?"/b":null;
      if(path==null)throw new java.io.IOException("Unexpected site query "+q);
      return new JSONObject().put("query",q).put("provider","Synthetic site QA").put("site_host",domain).put("links",new JSONArray().put(new JSONObject().put("url","https://example.org"+path).put("label","Kompostownik").put("snippet","STALE")).put(new JSONObject().put("url","https://example.net/foreign").put("label","Foreign")));
   }
'''
p.write_text(s.replace(needle,needle+stub))
