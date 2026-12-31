"""Inject synthetic version metadata only in the disposable QA build."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/PypiCompat063.java"
s=p.read_text();n=" static Meta read(String name,String version)throws Exception{"
assert s.count(n)==1
stub='\n  if(System.nanoTime()!=0){android.util.Log.i("BobPyPICompatQA",name+" "+version);if(!name.equals("DemoLib"))throw new java.io.IOException("Unexpected synthetic package");switch(version){\n'
for v,req in (("1.0.0",">=3.8,<3.12"),("2.0.0",">=3.12")):
 raw=json.dumps({"info":{"name":"DemoLib","version":v,"requires_python":req},"urls":[{"yanked":False,"packagetype":"bdist_wheel"}]})
 stub+='case '+json.dumps(v)+':return parse('+json.dumps(raw)+'.getBytes(java.nio.charset.StandardCharsets.UTF_8),name,version);\n'
stub+='default:throw new java.io.IOException("Unexpected synthetic version");}}\n'
p.write_text(s.replace(n,n+stub))
