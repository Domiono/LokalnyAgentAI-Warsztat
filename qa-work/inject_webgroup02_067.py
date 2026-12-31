"""Combined exact synthetic public read/query boundary for measure, mirrors, natural claim.
Disposable QA only; no fallback to network and no production patch.
"""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"bob-python"))
import research_measure_fixture067 as measure,research_mirrors_fixture067 as mirrors,research_naturalclaim_fixture067 as claim
root=base/"bob-android/src/pl/localagent/ai"
def quote(s):return json.dumps(s,ensure_ascii=False)
queries={
 "Urzadzenie Alfa masy":("BobMeasure067QA",measure.URLS[:1]),
 "Urzadzenie Beta masy":("BobMeasure067QA",measure.URLS[1:]),
 mirrors.QUERY:("BobMirrors067QA",mirrors.URLS),
 "Silnik Gamma obsluguje format XYZ":("BobNaturalClaim067QA",claim.URLS[:2]),
 "Silnik Gamma format XYZ":("BobNaturalClaim067QA",claim.URLS),
}
reads={}
for module,tag in [(measure,"BobMeasure067QA"),(mirrors,"BobMirrors067QA"),(claim,"BobNaturalClaim067QA")]:
 for u,v in zip(module.URLS,module.BODY):
  assert u not in reads
  reads[u]=(tag,v)
def injection(needle,code,path):
 p=root/path;s=p.read_text()
 assert s.count(needle)==1 and "QA WEBGROUP02 067 ONLY" not in s
 p.write_text(s.replace(needle,needle+code))
stub=['\n // QA WEBGROUP02 067 ONLY',' if(System.nanoTime()!=0){','  String tag;String[] urls;','  switch(query){']
for q,(tag,urls) in queries.items():
 stub.append('   case '+quote(q)+':tag='+quote(tag)+';urls=new String[]{'+','.join(map(quote,urls))+'};break;')
stub.extend(['   default:throw new java.io.IOException("Unexpected synthetic query "+query);','  }','  android.util.Log.i(tag,"search "+query);','  JSONArray links=new JSONArray();for(String u:urls)links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));','  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);',' }\n'])
injection("    static JSONObject search(String query)throws Exception{","\n".join(stub),"PublicSearch.java")
stub=['\n // QA WEBGROUP02 067 ONLY',' if(System.nanoTime()!=0){','  String tag,body;','  switch(address){']
for u,(tag,v) in reads.items():stub.append('   case '+quote(u)+':tag='+quote(tag)+';body='+quote(v)+';break;')
stub.extend(['   default:throw new java.io.IOException("Unexpected synthetic address "+address);','  }','  android.util.Log.i(tag,"read "+address);','  return extractPage(address,"<title>Synthetic QA</title><p>"+body+"</p>");',' }\n'])
injection("    static Page readPage(String address)throws Exception{","\n".join(stub),"PublicWeb.java")
