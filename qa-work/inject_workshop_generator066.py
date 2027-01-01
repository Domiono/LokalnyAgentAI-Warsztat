"""QA-only real loopback transport on selected synthetic repo, no external traffic."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text(encoding="utf-8")
needle='''        TurnCeiling071.require(TurnCeiling071.Effect.REMOTE);
        String token=workshop.load();'''
replace='''        TurnCeiling071.require(TurnCeiling071.Effect.REMOTE);
        if(new File(getFilesDir(),"qa-workshop-generator066").isFile()){
                android.util.Log.i("BobWorkshop066QA","QA_WORKSHOP_EXPLICIT_ENTER");
                ghSession=new GitHubControl("Example","Workshop",new GitHubControl.Transport(){
                    public JSONObject call(String method,String path,JSONObject data)throws Exception{
                        if(!"GET".equals(method)||!path.startsWith("/repos/Example/Workshop"))throw new IOException("QA forbids writes");
                        HttpURLConnection c=(HttpURLConnection)new URL("http://127.0.0.1:39862"+path).openConnection();
                        c.setRequestMethod(method);c.setInstanceFollowRedirects(false);c.setConnectTimeout(5000);c.setReadTimeout(5000);
                        c.setRequestProperty("Authorization","Bearer github_pat_synthetic");
                        try{int status=c.getResponseCode();if(status!=200)throw new GitHubControl.HttpFailure(status);
                            try(InputStream in=c.getInputStream()){return new JSONObject(readBounded(in,2000000));}
                        }finally{c.disconnect();}
                    }
                },makeStore());
                ui(()->{workshopStatus.setText("QA warsztat gotowy");ghStatus.setText("QA warsztat gotowy");status.setText("QA warsztat gotowy");showChatStatus("QA warsztat gotowy");refreshChatActions();});
                return;
        }
        String token=workshop.load();'''
assert s.count(needle)==1 and "qa-workshop-generator066" not in s
p.write_text(s.replace(needle,replace),encoding="utf-8")
