"""Disposable direct-URL tests; generic search forbidden."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
from direct_proof_fixture068 import *
src=root/"bob-android/src/pl/localagent/ai"
p=src/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+'\n if(System.nanoTime()!=0){android.util.Log.i("BobDirectProof068QA","search "+query);throw new java.io.IOException("Unexpected broad search");}\n'))
p=src/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobDirectProof068QA","read "+address);'
for i,u in enumerate(URLS):
 h="<p>"+(PARTIAL if i==3 else BODY)+"</p>"
 stub+='if(address.equals('+json.dumps(u)+')){'
 if i==0:stub+='if(qaAtlasFirst068++==0)throw new java.io.IOException("Synthetic unavailable");'
 stub+='return extractPage('+json.dumps(URLS[5] if i==4 else u)+','+json.dumps(h,ensure_ascii=False)+');}'
stub+='throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(needle,"    private static int qaAtlasFirst068=0;\n"+needle+stub))
