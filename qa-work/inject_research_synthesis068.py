"""QA-only exact synthetic provider boundary, actual existing general/current chat routes."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"bob-python"))
import research_synthesis_fixture068 as f
root=base/"bob-android/src/pl/localagent/ai"
q=lambda x:json.dumps(x,ensure_ascii=False)
p=root/"PublicSearch.java";s=p.read_text();n="    static JSONObject search(String query)throws Exception{";assert s.count(n)==1
stub=['\n // QA SYNTHESIS068 ONLY',' if(System.nanoTime()!=0){','  android.util.Log.i("BobSynthesis068QA","search "+query);String[] urls;switch(query){']
for k,vs in [(f.QUERY,f.URLS),("masa silnika Vega",f.URLS),(f.CURRENT_Q,f.CURRENT_URLS),(f.UNKNOWN_Q,[f.UNKNOWN_URL])]:
 stub.append("   case "+q(k)+":urls=new String[]{"+",".join(q(v) for v in vs)+"};break;")
stub.extend(['   default:throw new java.io.IOException("Unexpected synthetic query");','  }JSONArray links=new JSONArray();for(String url:urls)links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));return new JSONObject().put("query",query).put("links",links).put("provider","Synthetic QA");',' }\n'])
p.write_text(s.replace(n,n+"\n".join(stub)))
p=root/"PublicWeb.java";s=p.read_text();n="    static Page readPage(String address)throws Exception{";assert s.count(n)==1
stub=['\n // QA SYNTHESIS068 ONLY',' if(System.nanoTime()!=0){',' android.util.Log.i("BobSynthesis068QA","read "+address);switch(address){']
for i,u in enumerate(f.URLS):
 html="<title>Synthetic QA</title><p>"+f.INTRO[i]+"</p><p>"+f.NUMERIC[i]+"</p><p hidden>Masa silnika Vega wynosi 99 kg w fikcyjnym przykładzie testowym.</p>"
 stub.append("   case "+q(u)+":return extractPage(address,"+q(html)+");")
for i,u in enumerate(f.CURRENT_URLS):
 html='<head><title>Synthetic QA</title><meta property="article:published_time" content="2025-01-02"></head><body><p>'+f.CURRENT_BODY[i]+"</p></body>"
 stub.append("   case "+q(u)+":return extractPage(address,"+q(html)+");")
stub.append("   case "+q(f.UNKNOWN_URL)+":return extractPage(address,"+q("<title>fikcyjny stop Zorax</title><p>Unrelated material describing a completely different subject.</p><p hidden>fikcyjny stop Zorax UNVERIFIED 9999</p>")+");")
stub.extend(['   default:throw new java.io.IOException("Unexpected synthetic read");','  }',' }\n'])
p.write_text(s.replace(n,n+"\n".join(stub)))
