"""Synthetic public RSS bytes and article body only, disposable QA."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"bob-python"))
import feed_research_fixture067 as f
root=base/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA FEEDRESEARCH067 ONLY
 if(System.nanoTime()!=0){android.util.Log.i("BobFeedResearch067QA","search "+query);throw new java.io.IOException("Unexpected external search");}
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Feed readFeed(String address)throws Exception{"
assert s.count(needle)==1
stub='\n // QA FEEDRESEARCH067 ONLY\n if(System.nanoTime()!=0){android.util.Log.i("BobFeedResearch067QA","feed "+address);if(!address.equals('+json.dumps(f.FEED)+'))throw new java.io.IOException("Unexpected feed");return new Feed(address,'+json.dumps(f.XML.decode(),ensure_ascii=False)+'.getBytes(java.nio.charset.StandardCharsets.UTF_8));}\n'
s=s.replace(needle,needle+stub)
needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=['\n // QA FEEDRESEARCH067 ONLY',' if(System.nanoTime()!=0){','  android.util.Log.i("BobFeedResearch067QA","read "+address);','  switch(address){']
for u,body in zip(f.URLS,f.BODY):stub.append("   case "+json.dumps(u)+":return extractPage(address,"+json.dumps("<title>Synthetic QA</title><p>"+body+"</p>",ensure_ascii=False)+");")
stub.extend(['   default:throw new java.io.IOException("Unexpected synthetic address");','  }',' }\n'])
p.write_text(s.replace(needle,needle+"\n".join(stub)))
