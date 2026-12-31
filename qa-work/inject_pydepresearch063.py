"""Inject synthetic PyPI response only in disposable emulator build."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import python_dependency_research_fixture063 as fix
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/PypiInfo059.java"
s=p.read_text();n=" static synchronized JSONObject run(String name)throws Exception{"
assert s.count(n)==1
stub='\n  if(System.nanoTime()!=0){android.util.Log.i("BobPyPIQA",name);switch(name){\n'
for name in ("Pillow","PyYAML"):stub+='case '+json.dumps(name)+':return parse('+json.dumps(fix.raw(name).decode())+'.getBytes(java.nio.charset.StandardCharsets.UTF_8),name);\n'
stub+='default:android.util.Log.i("BobPyPIQA","unexpected");throw new java.io.IOException("Unexpected synthetic package");}}\n'
p.write_text(s.replace(n,n+stub))
