"""Synthetic public search/read boundary, disposable only."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA HTMLDOCUMENT068 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobHtmlDocument068QA","search "+query);
  if(!query.equals("instrukcja silnika Theta"))throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray().put(new JSONObject().put("url","https://example.com/theta-manual").put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
sys.path.insert(0,str(root.parents[4]/"bob-python"))
# Import fixture data; Java string literals are JSON-escaped.
import json
from html_document_fixture068 import HTML,DOCUMENT,URL,DOC_URL
stub=r'''
 // QA HTMLDOCUMENT068 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobHtmlDocument068QA","read "+address);
  if(address.equals("{URL}"))return extractPage(address,{HTML});
  if(address.equals("{DOC_URL}"))return extractPage(address,{DOCUMENT});
  throw new java.io.IOException("Unexpected synthetic address");
 }
'''
stub=stub.replace("{URL}",URL).replace("{DOC_URL}",DOC_URL).replace("{HTML}",json.dumps(HTML,ensure_ascii=False)).replace("{DOCUMENT}",json.dumps(DOCUMENT,ensure_ascii=False))
p.write_text(s.replace(needle,needle+stub))
