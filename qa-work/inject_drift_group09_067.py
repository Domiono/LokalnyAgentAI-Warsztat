"""Disposable synthetic exact same-address read with two temporal captures."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"bob-python"))
import research_drift_fixture067 as f
root=base/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();needle="    static JSONObject search(String query)throws Exception{"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+r'''
 // QA DRIFT067 ONLY
 if(query.equals("silnik Rho masa")){
  android.util.Log.i("BobDrift067QA","search "+query);if(!query.equals("silnik Rho masa"))throw new java.io.IOException("Unexpected synthetic query "+query);
  JSONArray links=new JSONArray();for(String url:new String[]{"https://example.com/rho-drift","https://example.org/rho-drift"})links.put(new JSONObject().put("url",url).put("label","Synthetic QA").put("snippet","UNVERIFIED 9999"));
  return new JSONObject().put("query",query).put("provider","Synthetic QA").put("links",links);
 }
'''))
p=root/"PublicWeb.java";s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1
q=lambda x:json.dumps(x,ensure_ascii=False)
html=lambda v:q("<title>Synthetic QA</title><p hidden>Silnik Rho masa wynosi 99 kg w fikcyjnym przykładzie testowym.</p><p>"+v+"</p>")
stub='''    static final java.util.concurrent.atomic.AtomicInteger readsDrift067=new java.util.concurrent.atomic.AtomicInteger();
'''+needle+'''
 // QA DRIFT067 ONLY
 if(address.equals("https://example.com/rho-drift")||address.equals("https://example.org/rho-drift")){
  android.util.Log.i("BobDrift067QA","read "+address);
  if(address.equals('''+q(f.URLS[0])+'''))return extractPage(address,readsDrift067.incrementAndGet()==1?'''+html(f.BEFORE)+''':'''+html(f.AFTER)+''');
  if(address.equals('''+q(f.URLS[1])+'''))return extractPage(address,'''+html(f.BODY2)+''');
  throw new java.io.IOException("Unexpected synthetic read");
 }
'''
p.write_text(s.replace(needle,stub))
