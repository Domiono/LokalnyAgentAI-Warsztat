"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA SOURCEDOCUMENT066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobSourceDocument066QA","search "+query);
  if(!query.equals("instrukcja silnika Gamma"))throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray().put(new JSONObject().put("url","https://example.com/manual").put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA SOURCEDOCUMENT066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobSourceDocument066QA","read "+address);
  if(address.equals("https://example.com/manual"))return extractPage(address,"<title>Synthetic QA</title><p>Instrukcja silnika Gamma zawiera przykładowe parametry i sposób montażu.</p><a href=\"/manual.txt\">Instrukcja TXT</a><a href=\"/manual.pdf\">Instrukcja PDF</a>");
  if(address.equals("https://example.com/manual.txt"))return extractDocument(address,"Instrukcja testowa silnika Gamma\r\n\r\nNapięcie znamionowe w fikcyjnym przykładzie wynosi 24 V.\r\nWiersz czwarty jest osobnym fragmentem instrukcji.\r\n".getBytes(java.nio.charset.StandardCharsets.UTF_8),"text/plain; charset=utf-8");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
