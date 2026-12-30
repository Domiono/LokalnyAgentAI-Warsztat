"""Only in an ephemeral QA checkout; modify two network adapters, never release."""
import os,sys,json
from pathlib import Path
from multifacet060_fixture import *
if os.environ.get("BOB_TEST_ONLY")!="1" or sys.argv[1:]!=["--test-only"]:
 raise SystemExit("test only")
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"SiteResearch055.java";s=p.read_text()
needle="String domain=host(site);q=query(q);JSONArray links=new JSONArray();"
assert s.count(needle)==1 and "QA MULTIFACET" not in s
stub='\n  // QA MULTIFACET ONLY\n  if(domain.equals("example.org"))return new JSONObject().put("query",q).put("links",new JSONArray().put(new JSONObject().put("url",q.contains("niedostepny")?'+json.dumps(FAIL)+':'+json.dumps(URL)+').put("label","synthetic").put("snippet",'+json.dumps(OLD,ensure_ascii=False)+'))).put("provider","synthetic").put("site_host",domain);'
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text()
needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA MULTIFACET" not in s
stub='\n        // QA MULTIFACET ONLY\n        if(address.equals('+json.dumps(FAIL)+'))throw new UnknownHostException("synthetic outage");\n        if(address.equals('+json.dumps(URL)+'))return extractPage('+json.dumps(FINAL)+','+json.dumps(HTML,ensure_ascii=False)+');'
p.write_text(s.replace(needle,needle+stub))

p=root/"PublicSearch.java";s=p.read_text()
needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1 and "QA MULTIFACET" not in s
stub='\n        // QA MULTIFACET ONLY\n        if(query.contains("kompostowania"))return new JSONObject().put("links",new JSONArray().put(new JSONObject().put("url",'+json.dumps(COMPOST_URL)+').put("label","synthetic").put("snippet","archived 99"))).put("provider","synthetic");'
p.write_text(s.replace(needle,needle+stub))
p=root/"PublicWeb.java";s=p.read_text()
needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub='\n        // QA COMPOST ONLY\n        if(address.equals('+json.dumps(COMPOST_URL)+'))return extractPage('+json.dumps(COMPOST_URL)+','+json.dumps(COMPOST_HTML,ensure_ascii=False)+');'
p.write_text(s.replace(needle,needle+stub))
