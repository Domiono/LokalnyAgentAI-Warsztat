"""Synthetic public page boundary, disposable only."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"bob-python"))
import site_compare_fixture067 as f
root=base/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA SITECOMPARE067 ONLY
 if(System.nanoTime()!=0){android.util.Log.i("BobSiteCompare067QA","search "+query);throw new java.io.IOException("Unexpected external search");}
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
stub=['\n // QA SITECOMPARE067 ONLY',' if(System.nanoTime()!=0){','  android.util.Log.i("BobSiteCompare067QA","read "+address);','  switch(address){']
for i,u in enumerate(f.ROOTS):
 html="<title>Synthetic QA</title><p>Strona główna przykładowego publicznego serwisu testowego.</p><nav><a href='/cennik067'>Cennik wynajmu</a><a href='"+f.ROOTS[1-i]+"/obcy'>Cennik wynajmu innej domeny</a><a href='/konto'>Konto</a></nav>"
 stub.append("   case "+json.dumps(u)+":return extractPage("+json.dumps(u+"/")+","+json.dumps(html,ensure_ascii=False)+");")
for u,v in zip(f.URLS,f.BODY):stub.append("   case "+json.dumps(u)+":return extractPage(address,"+json.dumps("<title>Synthetic QA</title><p>"+v+"</p>",ensure_ascii=False)+");")
stub.extend(['   default:throw new java.io.IOException("Unexpected synthetic address");','  }',' }\n'])
p.write_text(s.replace(needle,needle+"\n".join(stub)))
