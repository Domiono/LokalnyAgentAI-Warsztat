"""Disposable synthetic exact query + actual extractPage for matrix follow-up."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"bob-python"))
import research_matrixfollow_fixture067 as f
root=base/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA MATRIXFOLLOW067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobMatrixFollow067QA","search "+query);String url;
  switch(query){
   case "Modul Kappa renderowania":url="https://example.com/kappa-render";break;
   case "Modul Lambda renderowania":url="https://example.org/lambda-render";break;
   case "Modul Lambda license":url="https://example.net/lambda-license";break;
   default:throw new java.io.IOException("Unexpected synthetic query "+query);
  }
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",new JSONArray().put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999")));
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
q=lambda x:json.dumps(x,ensure_ascii=False)
stub=['\n // QA MATRIXFOLLOW067 ONLY',' if(System.nanoTime()!=0){','  android.util.Log.i("BobMatrixFollow067QA","read "+address);','  switch(address){']
for u,b in zip(f.URLS,f.BODY):
 html="<title>Synthetic QA</title><p hidden>Moduł Lambda license UNVERIFIED 9999</p>"+"".join("<p>"+x+"</p>" for x in b)
 stub.append('   case '+q(u)+':return extractPage(address,'+q(html)+');')
stub.extend(['   default:throw new java.io.IOException("Unexpected synthetic read");','  }',' }\n'])
p.write_text(s.replace(needle,needle+"\n".join(stub)))
