"""Synthetic public search/read boundary, disposable only."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"bob-python"))
import research_freshness_fixture067 as f
root=base/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA FRESHNESS067 ONLY
 if(System.nanoTime()!=0){
  android.util.Log.i("BobFreshness067QA","search "+query);
  if(!query.equals("porcie sigma aktualnosci"))throw new java.io.IOException("Unexpected query "+query);
  JSONArray links=new JSONArray();for(String u:new String[]{"https://example.com/old","https://example.org/undated","https://example.net/future","https://example.edu/new","https://example.io/newer"})links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=['\n // QA FRESHNESS067 ONLY',' if(System.nanoTime()!=0){','  android.util.Log.i("BobFreshness067QA","read "+address);','  switch(address){']
for u,day,body in zip(f.URLS,f.DATES,f.BODY):
 meta=f'<meta property="article:published_time" content="{day}">' if day else ""
 html="<head><title>Synthetic QA</title>"+meta+"</head><body><p>"+body+"</p></body>"
 stub.append("   case "+json.dumps(u)+":return extractPage(address,"+json.dumps(html,ensure_ascii=False)+");")
stub.extend(['   default:throw new java.io.IOException("Unexpected synthetic address");','  }',' }\n'])
p.write_text(s.replace(needle,needle+"\n".join(stub)))
