"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA SITEQUESTION066 ONLY
 if(System.nanoTime()!=0){android.util.Log.i("BobSiteQuestion066QA","search "+query);throw new java.io.IOException("Unexpected external search");}
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA SITEQUESTION066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobSiteQuestion066QA","read "+address);
  if(address.equals("https://example.com")||address.equals("https://example.com/"))return extractPage("https://example.com/","<title>Synthetic QA</title><p>Przykładowy cennik wynajmu dostępny jest w osobnej sekcji testowej.</p><a href=\"/pomoc\">Pomoc</a><a href=\"/cennik\">Cennik wynajmu</a><a href=\"https://example.org/cennik\">Cennik wynajmu</a><a href=\"/konto\">Konto</a>");
  if(address.equals("https://example.com/cennik"))return extractPage(address,"<title>Cennik wynajmu</title><p>Cennik wynajmu w tej fikcyjnej witrynie testowej: urządzenie A kosztuje 73 zł za dobę.</p><a href=\"/\">Start</a>");
  if(address.equals("https://example.com/pomoc"))return extractPage(address,"<title>Pomoc</title><p hidden>Cennik wynajmu UNVERIFIED 9999</p><p>Przykładowa publiczna pomoc użytkownika, niezwiązana z wyceną urządzeń.</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
