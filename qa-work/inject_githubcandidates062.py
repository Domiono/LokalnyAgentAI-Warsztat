"""Inject synthetic network only in disposable emulator build."""
import os,sys,json
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import github_candidates_fixture062 as fix
root=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai"
p=root/"PublicSearch.java";s=p.read_text();n="    static JSONObject specialized(String scope,String query)throws Exception{"
assert s.count(n)==1
result=json.dumps(json.dumps(fix.search("github",fix.Q)))
stub='''\n        if(System.nanoTime()!=0){
            if(!scope.equals("github")||!query.equals("Godot pathfinding"))throw new java.io.IOException("Unexpected synthetic query");
            return new JSONObject('''+result+''');
        }
'''
p.write_text(s.replace(n,n+stub))
p=root/"GithubIssueDetail060.java";s=p.read_text();n=" static byte[] fetch(String path)throws Exception{"
assert s.count(n)==1
stub="\n  if(System.nanoTime()!=0){switch(path){\n"
for repo in fix.REPOS[:2]:
 for tail in ("","/readme"):
  path="/repos/"+repo+tail
  try:data=json.dumps(fix.fetch(path).decode());stub+='case '+json.dumps(path)+':return '+data+'.getBytes(java.nio.charset.StandardCharsets.UTF_8);\n'
  except OSError:stub+='case '+json.dumps(path)+':throw new java.io.IOException("QA unavailable");\n'
stub+='default:throw new java.io.IOException("Unexpected synthetic path");}}\n'
p.write_text(s.replace(n,n+stub))
