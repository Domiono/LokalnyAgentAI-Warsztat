"""Inject provider transport boundary only; real fallback routing remains."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/"bob-python"))
from provider_failure_fixture068 import *
src=root/"bob-android/src/pl/localagent/ai"
p=src/"PublicSearch.java";s=p.read_text();needle="    static JSONObject general(String query)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobProviderFailure068QA","general "+query);'
stub+='if(query.equals('+json.dumps(QUERY)+')||query.equals('+json.dumps(STOP_QUERY)+'))throw new java.net.UnknownHostException("DO_NOT_DISPLAY_PRIVATE_ERROR");'
stub+='if(query.equals('+json.dumps(TECH_QUERY)+'))throw new PublicWeb.RateLimit("DO_NOT_DISPLAY_PRIVATE_ERROR");'
stub+='if(query.equals('+json.dumps(CHALLENGE_QUERY)+')){PublicHtmlSearch.parse("<div class=\\\"challenge-form\\\">captcha</div>");throw new java.io.IOException("No challenge verdict");}throw new java.io.IOException("Unexpected synthetic query");}\n'
s=s.replace(needle,needle+stub);needle="    static JSONObject specialized(String scope,String query)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobProviderFailure068QA","specialized "+scope+" "+query);'
stub+='if(scope.equals("github")&&query.equals('+json.dumps(TECH_QUERY)+'))throw new java.io.IOException("Publiczne źródło zwróciło HTTP 403.");'
stub+='if(scope.equals("github")&&query.equals('+json.dumps(STOP_QUERY)+')){long until=System.nanoTime()+25_000_000_000L;while(System.nanoTime()<until){ResearchStop059.check();Thread.sleep(25);}throw new java.io.IOException("Stop did not arrive");}'
stub+='if(scope.equals("wiki")&&query.equals('+json.dumps(CHALLENGE_QUERY)+'))return new JSONObject().put("query",query).put("provider","Wyniki tylko z polskiej Wikipedii").put("links",new JSONArray().put(new JSONObject().put("url",'+json.dumps(CHALLENGE_PAGE)+').put("label","Synthetic QA").put("snippet","UNVERIFIED 9999")));'
stub+='if(scope.equals("wiki"))throw new java.net.UnknownHostException("DO_NOT_DISPLAY_PRIVATE_ERROR");throw new java.io.IOException("Unexpected synthetic provider");}\n'
p.write_text(s.replace(needle,needle+stub))
p=src/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub='\n if(System.nanoTime()!=0){android.util.Log.i("BobProviderFailure068QA","read "+address);if(address.equals('+json.dumps(CHALLENGE_PAGE)+'))return extractPage(address,'+json.dumps("<p>"+BODY+"</p>",ensure_ascii=False)+');throw new java.io.IOException("Unexpected synthetic address");}\n'
p.write_text(s.replace(needle,needle+stub))
