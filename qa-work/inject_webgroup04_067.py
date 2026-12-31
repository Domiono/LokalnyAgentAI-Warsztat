"""One exact-dispatch synthetic search/read/feed fixture for four independent 0.67 web cases.
Only disposable QA; unknown routes fail closed, never use network.
"""
import json,os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"bob-python"))
import feed_research_fixture067 as feed
import site_compare_fixture067 as site
root=base/"bob-android/src/pl/localagent/ai"
q=lambda s:json.dumps(s,ensure_ascii=False)
p=root/"PublicSearch.java";s=p.read_text()
needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
stub=r'''
 // QA WEBGROUP04 067 ONLY
 if(System.nanoTime()!=0){
  String tag,provider;String[] urls;
  switch(query){
   case "GammaRT sledzenie promieni":tag="BobBilingual067QA";provider="Publiczne wyniki DuckDuckGo (HTML, bez logowania)";urls=new String[]{"https://example.com/bilingualweak"};break;
   case "silnik Zeta masa":tag="BobAddSource067QA";provider="Synthetic QA";urls=new String[]{"https://example.com/zeta"};break;
   default:android.util.Log.i("BobWebGroup04067QA","unexpected search "+query);throw new java.io.IOException("Unexpected synthetic query "+query);
  }
  android.util.Log.i(tag,"search "+query);
  JSONArray links=new JSONArray();for(String u:urls)links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider",provider).put("links",links);
 }
'''
s=s.replace(needle,needle+stub)
needle="    static JSONObject general(String query)throws Exception{"
assert s.count(needle)==1
s=s.replace(needle,needle+r'''
 // QA WEBGROUP04 067 ONLY
 if(System.nanoTime()!=0){
  if(!query.equals("GammaRT ray tracing")){android.util.Log.i("BobWebGroup04067QA","unexpected focus "+query);throw new java.io.IOException("Unexpected synthetic focus "+query);}
  android.util.Log.i("BobBilingual067QA","focus "+query);
  JSONArray links=new JSONArray();for(String u:new String[]{"https://example.com/bilingualweak","https://example.org/ray","https://example.net/ray"})links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Publiczne wyniki DuckDuckGo (HTML, bez logowania)").put("links",links);
 }
''')
p.write_text(s)
p=root/"PublicWeb.java";s=p.read_text()
needle="    static Feed readFeed(String address)throws Exception{"
assert s.count(needle)==1
s=s.replace(needle,needle+'\n // QA WEBGROUP04 067 ONLY\n if(System.nanoTime()!=0){if(!address.equals('+q(feed.FEED)+')){android.util.Log.i("BobWebGroup04067QA","unexpected feed "+address);throw new java.io.IOException("Unexpected feed");}android.util.Log.i("BobFeedResearch067QA","feed "+address);return new Feed(address,'+q(feed.XML.decode())+'.getBytes(java.nio.charset.StandardCharsets.UTF_8));}\n')
needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
rows={}
def row(tag,u,body,actual=None,raw=False):
 assert u not in rows,u
 rows[u]=(tag,actual or u,body if raw else "<title>Synthetic QA</title><p>"+body+"</p>")
for u,body in zip(["https://example.com/bilingualweak","https://example.org/ray","https://example.net/ray"],["GammaRT to fikcyjny przykładowy moduł testowy o innej funkcji.","GammaRT ray tracing uses a fictional rendering example for this test.","GammaRT ray tracing is described in an independent synthetic test paragraph."]):row("BobBilingual067QA",u,body)
for u,v in [("https://example.com/zeta",5),("https://example.org/zeta",7)]:row("BobAddSource067QA",u,f"Silnik Zeta — masa wynosi {v} kg w fikcyjnym przykładzie testowym.")
for u,body in zip(feed.URLS,feed.BODY):row("BobFeedResearch067QA",u,body)
for i,u in enumerate(site.ROOTS):
 html="<title>Synthetic QA</title><p>Strona główna przykładowego publicznego serwisu testowego.</p><nav><a href='/cennik067'>Cennik wynajmu</a><a href='"+site.ROOTS[1-i]+"/obcy'>Cennik wynajmu innej domeny</a><a href='/konto'>Konto</a></nav>"
 row("BobSiteCompare067QA",u,html,u+"/",True)
for u,body in zip(site.URLS,site.BODY):row("BobSiteCompare067QA",u,body)
stub=['\n // QA WEBGROUP04 067 ONLY',' if(System.nanoTime()!=0){','  switch(address){']
for u,(tag,actual,html) in rows.items():stub.append('   case '+q(u)+':android.util.Log.i('+q(tag)+',"read "+address);return extractPage('+q(actual)+','+q(html)+');')
stub.extend(['   default:android.util.Log.i("BobWebGroup04067QA","unexpected read "+address);throw new java.io.IOException("Unexpected synthetic address");','  }',' }\n'])
p.write_text(s.replace(needle,needle+"\n".join(stub)))
