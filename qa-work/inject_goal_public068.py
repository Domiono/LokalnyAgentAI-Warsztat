"""Synthetic public search/read boundaries ONLY. Exercise actual natural/explicit routes."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"bob-python"))
import goal_public_fixture068 as f
root=base/"bob-android/src/pl/localagent/ai"
q=lambda x:json.dumps(x,ensure_ascii=False)
p=root/"PublicSearch.java";s=p.read_text();n="    static JSONObject search(String query)throws Exception{";assert s.count(n)==1
p.write_text(s.replace(n,n+r'''
 // QA GOALPUBLIC068 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobGoalPublic068QA","search "+query);if(!query.equals("falownik sigma")&&!query.equals("falownik Sigma"))throw new java.io.IOException("Unexpected synthetic query "+query);
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",new JSONArray().put(new JSONObject().put("url","https://example.com/sigma-goal068").put("label","Synthetic QA").put("snippet","UNVERIFIED 9999")));
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();n="    static Page readPage(String address)throws Exception{";assert s.count(n)==1
html="<title>Synthetic QA</title><p hidden>UNVERIFIED 9999</p><p>"+f.BODY+"</p><nav><a href='/manual'>Instrukcja</a></nav>"
p.write_text(s.replace(n,n+'''
 // QA GOALPUBLIC068 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobGoalPublic068QA","read "+address);
  if(!address.equals('''+q(f.URL)+'''))throw new java.io.IOException("Unexpected synthetic read");
  return extractPage(address,'''+q(html)+''');
 }
'''))
