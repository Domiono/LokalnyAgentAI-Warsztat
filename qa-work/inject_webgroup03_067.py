"""Combined disposable fixture-only public network boundary for web group 03."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"bob-python"))
import browser_savedsource_fixture067 as saved,research_freshness_fixture067 as fresh,research_linkfacet_fixture067 as linked
root=base/"bob-android/src/pl/localagent/ai"
qmap={saved.QUERY:("BobSavedSource067QA",[saved.URL]),fresh.QUERY:("BobFreshness067QA",fresh.URLS),linked.QUERY:("BobLinkFacet067QA",linked.URLS[:1])}
pages={
 saved.URL:("BobSavedSource067QA","<title>Synthetic QA</title><p>"+saved.BODY+"</p><a href='/manual'>Instrukcja</a>"),
 linked.URLS[0]:("BobLinkFacet067QA","<title>Synthetic QA</title><p>"+linked.BODY[0]+"</p><a href='/license'>Licencja</a><a href='/konto'>Licencja</a><a href='https://example.org/license'>Licencja</a><a href='/license.pdf'>Licencja PDF</a>"),
 linked.URLS[1]:("BobLinkFacet067QA","<title>Synthetic QA</title><p>"+linked.BODY[1]+"</p>"),
}
for u,day,body in zip(fresh.URLS,fresh.DATES,fresh.BODY):
 assert u not in pages
 meta=f'<meta property="article:published_time" content="{day}">' if day else ""
 pages[u]=("BobFreshness067QA","<head><title>Synthetic QA</title>"+meta+"</head><body><p>"+body+"</p></body>")
def q(s):return json.dumps(s,ensure_ascii=False)
def inject(path,needle,code):
 p=root/path;s=p.read_text();assert s.count(needle)==1 and "QA WEBGROUP03 067 ONLY" not in s;p.write_text(s.replace(needle,needle+"\n".join(code)))
stub=['\n // QA WEBGROUP03 067 ONLY',' if(System.nanoTime()!=0){','  String tag;String[] urls;','  switch(query){']
for query,(tag,urls) in qmap.items():stub.append('   case '+q(query)+':tag='+q(tag)+';urls=new String[]{'+','.join(map(q,urls))+'};break;')
stub.extend(['   default:throw new java.io.IOException("Unexpected synthetic query "+query);','  }','  android.util.Log.i(tag,"search "+query);','  JSONArray links=new JSONArray();for(String u:urls)links.put(new JSONObject().put("url",u).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));','  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);',' }\n'])
inject("PublicSearch.java","    static JSONObject search(String query)throws Exception{",stub)
stub=['\n // QA WEBGROUP03 067 ONLY',' if(System.nanoTime()!=0){','  String tag,html;','  switch(address){']
for url,(tag,html) in pages.items():stub.append('   case '+q(url)+':tag='+q(tag)+';html='+q(html)+';break;')
stub.extend(['   default:throw new java.io.IOException("Unexpected synthetic address "+address);','  }','  android.util.Log.i(tag,"read "+address);','  return extractPage(address,html);',' }\n'])
inject("PublicWeb.java","    static Page readPage(String address)throws Exception{",stub)
