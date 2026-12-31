"""Disposable provider and body fixture; fail closed on unexpected addresses."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
from research_recovery_body_fixture069 import *
src=root/"bob-android/src/pl/localagent/ai"
p=src/"PublicSearch.java";s=p.read_text()
needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
def results(urls,provider):
 return 'JSONArray links=new JSONArray();'+''.join('links.put(new JSONObject().put("url",'+json.dumps(u)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));' for u in urls)+'return new JSONObject().put("query",query).put("provider",'+json.dumps(provider,ensure_ascii=False)+').put("links",links);'
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobRecoveryBody069QA","search "+query);if(!query.equals('+json.dumps(QUERY)+'))throw new java.io.IOException("Unexpected synthetic query");'+results([DECOY],"Publiczne wyniki DuckDuckGo (HTML, bez logowania)")+'}\n'
s=s.replace(needle,needle+stub)
needle="    static JSONObject specialized(String scope,String query)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){ android.util.Log.i("BobRecoveryBody069QA","specialized "+scope+" "+query);if(!scope.equals("wiki")||!query.equals('+json.dumps(QUERY)+'))throw new java.io.IOException("Unexpected synthetic fallback");'+results([DECOY]+URLS,"Wyniki tylko z polskiej Wikipedii")+'}\n'
p.write_text(s.replace(needle,needle+stub))
p=src/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobRecoveryBody069QA","read "+address);'
for u,h in zip([DECOY]+URLS+REFS,["<title>Not relevant</title><p>This document describes a fictional unrelated topic.</p>"]+HTML+ALT_HTML):stub+='if(address.equals('+json.dumps(u)+'))return extractPage(address,'+json.dumps(h,ensure_ascii=False)+');'
stub+='throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(needle,needle+stub))
