"""Synthetic search HTML injection; production PublicHtmlSearch parser unchanged."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicHtmlSearch.java";s=p.read_text();needle=" static List<String[]> query(String text)throws Exception{"
assert s.count(needle)==1 and "QA TRACKING066 ONLY" not in s
stub=r'''
 // QA TRACKING066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobTracking066QA","search "+text);
  if(!text.equals("fermentacja mlekowa"))throw new IOException("Unexpected synthetic query");
  return parse("<a class=\"result__a\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org%2Ffermentacja%3Futm_source%3Dabc%26utm_medium%3Dweb%26fbclid%3DSECRET_TRACKER%23opis&amp;rut=demo\">Synthetic QA</a><a class=\"result__a\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org%2Ffermentacja%3Futm_source%3Dother&amp;rut=demo\">Synthetic QA</a><a class=\"result__snippet\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org%2Ffermentacja%3Futm_source%3Dthird&amp;rut=demo\">Unverified snippet</a><a class=\"result__a\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2F%3Futm_source%3Dabc%26token%3DSECRET_TOKEN&amp;rut=demo\">Synthetic QA</a><a class=\"result__a\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2F%3Fid%3D123&amp;rut=demo\">Synthetic QA</a><a class=\"result__a\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fadmin%3Futm_source%3Dabc&amp;rut=demo\">Synthetic QA</a><a class=\"result__a\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2F127.0.0.1%2F%3Futm_source%3Dabc&amp;rut=demo\">Synthetic QA</a><a class=\"result__a\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fuser%3Apass%40example.com%2F%3Futm_source%3Dabc&amp;rut=demo\">Synthetic QA</a><a class=\"result__a\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fpath%3Futm_source%3Dabc%26utm_source%3Dduplicate&amp;rut=demo\">Synthetic QA</a><a class=\"result__a\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fpath%23token%3DSECRET&amp;rut=demo\">Synthetic QA</a><a class=\"result__a\" href=\"https://example.net/poradnik?gclid=TRACKER#tekst\">Synthetic QA</a><a class=\"result__a\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.net%2Fporadnik%3Futm_campaign%3Dignored&amp;rut=demo\">Synthetic QA</a><a class=\"result__a result__a--ad\" href=\"//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fad%3Futm_source%3Dabc&amp;rut=demo\">Synthetic QA</a>");
 }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA TRACKING066 ONLY" not in s
stub=r'''
 // QA TRACKING066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobTracking066QA","read "+address);
  if(address.equals("https://example.org/fermentacja")||address.equals("https://example.net/poradnik"))return extractPage(address,"<p>Fermentacja mlekowa to proces rozkładu cukrów do kwasu mlekowego.</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
