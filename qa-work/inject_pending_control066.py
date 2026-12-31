"""Optional synthetic GitHub transport in disposable QA build only.
Uses production ChatFlow.stage and GitHubControl.planFile, but no real network."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text();needle="        final String pendingCommand066=PendingControl066.request(text);"
assert s.count(needle)==1 and "QA synthetic pending operation" not in s
stub=r'''
        // BOB TEST ONLY: actual local ChatFlow staging, synthetic read-only transport.
        if(text.equals("QA synthetic pending operation")){
            hideKeyboard();chatInput.setText("");chatAppend("user",text);
            try{
                if(ghPlan!=null||chatFlow.hasRun())throw new IOException("Synthetic QA requires no pending remote task.");
                ghSession=new GitHubControl("synthetic","bobqa",(method,path,data)->{
                    if(!"GET".equals(method)){android.util.Log.e("BobPendingQA","QA forbidden mutation");throw new IOException("Synthetic QA transport prohibits all mutation.");}
                    android.util.Log.i("BobPendingQA","QA remote read");
                    if(path.equals("/repos/synthetic/bobqa"))return new JSONObject().put("full_name","synthetic/bobqa").put("default_branch","main").put("private",true);
                    if(path.contains("/actions/workflows?"))return new JSONObject().put("workflows",new JSONArray().put(new JSONObject().put("state","active").put("id","123").put("name","Synthetic QA").put("path",".github/workflows/photo.yml")));
                    if(path.endsWith("/git/ref/heads/main"))return new JSONObject().put("ref","refs/heads/main").put("object",new JSONObject().put("sha","aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"));
                    if(path.contains("/contents/"))return new JSONObject().put("type","file").put("encoding","base64").put("size",2).put("content","e30=").put("sha","bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb");
                    throw new IOException("Unexpected synthetic endpoint");
                },makeStore());
                ghPlan=chatFlow.stage(ghSession,"image",new JSONObject().put("prompt","Synthetic photo").put("width",512).put("height",512).put("steps",4).put("seed",42));
                chatAppend("assistant","Synthetic pending GitHub plan");refreshChatActions();
            }catch(Exception e){chatReply("Synthetic plan failed: "+e.getMessage());}
            return;
        }
'''
p.write_text(s.replace(needle,stub+needle))
