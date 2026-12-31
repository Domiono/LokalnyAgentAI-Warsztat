"""Inject deterministic network boundary only into disposable build."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA BROWSER066 ONLY" not in s
stub=r'''
 // QA BROWSER066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobBrowser066QA","search "+query);
  if(!query.equals("publiczny test"))throw new java.io.IOException("Unexpected synthetic query "+query);
  JSONArray links=new JSONArray().put(new JSONObject().put("url","https://example.org/a").put("label","Alpha").put("snippet","Niezweryfikowany wynik"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA BROWSER066 ONLY" not in s
stub=r'''
 // QA BROWSER066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobBrowser066QA","read "+address);
  if(address.equals("https://example.org/fail"))throw new HttpError(404);
  if(address.equals("https://example.org/a"))return extractPage(address,"<title>Synthetic page Alpha</title><p>Tekst strony Alpha zawiera przykładową instrukcję odczytu.</p><a href=\"/b\">Czytaj Beta</a><a href=\"/c\">Czytaj Gamma</a><a href=\"https://private.example.net/account\">Prywatny</a>");
  if(address.equals("https://example.org/b"))return extractPage(address,"<title>Synthetic page Beta</title><p>Tekst strony Beta zawiera przykładową instrukcję historii.</p><a href=\"/fail\">Nieudany odczyt</a>");
  if(address.equals("https://example.org/c"))return extractPage(address,"<title>Synthetic page Gamma</title><p>Tekst strony Gamma zawiera przykładową instrukcję nawigacji.</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"VisualWebFetch.java";s=p.read_text();needle=" static Result get(String address,VisualWebPolicy.Budget budget,boolean page,String requiredHost)throws Exception {"
assert s.count(needle)==1 and "QA BROWSER066 ONLY" not in s
stub=r'''
 // QA BROWSER066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobBrowser066QA","visual "+address);
  if(page&&address.equals("https://example.org/a"))return new Result(address,"text/html","<h1>Actual visual synthetic Alpha</h1>".getBytes(java.nio.charset.StandardCharsets.UTF_8));
  throw new IOException("Unexpected synthetic visual resource");
 }
'''
p.write_text(s.replace(needle,needle+stub))
