"""Synthetic matrix fixture only, proves actual search/read orchestration."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA MATRIX066 ONLY" not in s
stub=r'''
 // QA MATRIX066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobMatrix066QA","search "+query);
  String[] urls;
  if(query.equals("Inkscape license"))urls=new String[]{"https://example.org/shared"};
  else if(query.equals("Krita eksportu SVG"))urls=new String[]{"https://example.org/shared","https://example.net/export"};
  else throw new java.io.IOException("Unexpected synthetic query "+query);
  JSONArray links=new JSONArray();for(String u:urls)links.put(new JSONObject().put("url",u).put("label",query).put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA MATRIX066 ONLY" not in s
stub=r'''
 // QA MATRIX066 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobMatrix066QA","read "+address);
  if(address.equals("https://example.org/shared"))return extractPage(address,"<title>Synthetic QA</title><p hidden>Krita eksport SVG UNVERIFIED 9999</p><p>Inkscape license jest przykładową fikcyjną deklaracją tylko do sprawdzenia mechanizmu.</p><p>Krita license jest inną przykładową fikcyjną deklaracją tylko do sprawdzenia mechanizmu.</p><p>Inkscape eksport SVG to hipotetyczny opis operacji wyłącznie w teście.</p>");
  if(address.equals("https://example.net/export"))return extractPage(address,"<title>Synthetic QA</title><p hidden>Krita eksport SVG UNVERIFIED 9999</p><p>Krita eksport SVG to hipotetyczny opis innej operacji wyłącznie w teście.</p>");
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
p.write_text(s.replace(needle,needle+stub))
