"""Disposable QA cut at actual GitHub Http lower entry; no real outbound packets."""
import os,sys,pathlib
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
p=pathlib.Path(sys.argv[1])/'src/pl/localagent/ai/GitHubControl.java';s=p.read_text()
a='''        @Override public JSONObject call(String method,String path,JSONObject data)throws Exception {
            TurnCeiling071.require(TurnCeiling071.Effect.REMOTE);'''
b=a+'''\n            if(qaGitHubCut071()){android.util.Log.i("BobCeiling071","QA_GITHUB_ENTER");throw new IOException("QA GitHub transport cut");}'''
assert s.count(a)==1;s=s.replace(a,b);a='        @Override public byte[] artifactZip(String path)throws Exception{';assert s.count(a)==1;s=s.replace(a,'        private static boolean qaGitHubCut071(){return true;}\n'+a);p.write_text(s)
