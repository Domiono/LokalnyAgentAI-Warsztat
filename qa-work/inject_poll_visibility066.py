"""QA-only already-approved synthetic saved run, actual read-only HTTP transport."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text()
needle='        if(!busy)ghStartup();'
replace='''        if(new File(getFilesDir(),"qa-poll-visibility066").isFile()){
            job("QA warsztat",()->{
                ghSession=new GitHubControl("Example","Workshop",new GitHubControl.Transport(){
                    public JSONObject call(String method,String path,JSONObject data)throws Exception{
                        if(!"GET".equals(method)||!path.startsWith("/repos/Example/Workshop"))throw new IOException("QA forbids writes");
                        HttpURLConnection c=(HttpURLConnection)new URL("http://127.0.0.1:39863"+path).openConnection();
                        c.setRequestMethod(method);c.setInstanceFollowRedirects(false);c.setConnectTimeout(5000);c.setReadTimeout(5000);
                        try{if(c.getResponseCode()!=200)throw new IOException("QA network unavailable");
                            try(InputStream in=c.getInputStream()){return new JSONObject(readBounded(in,2000000));}
                        }finally{c.disconnect();}
                    }
                },makeStore());
                // Fixture seed is only an existing synthetic run, never an actual approval/dispatch.
                if(!prefs.getBoolean("qa_poll_seeded066",false)){
                    if(!prefs.edit().putString("chat_repo",ghSession.info().getString("repo")).putString("chat_run","733").putInt("chat_attempts",0).putBoolean("qa_poll_seeded066",true).commit())throw new IOException("QA seed failed");
                }
                chatFlow.restore(ghSession,prefs.getString("chat_repo",""),prefs.getString("chat_run",""),prefs.getInt("chat_attempts",0));
                ui(()->{workshopStatus.setText("QA warsztat gotowy");status.setText("QA warsztat gotowy");showChatStatus("QA warsztat gotowy");refreshChatActions();});
            });
        }else if(!busy)ghStartup();'''
assert s.count(needle)==1 and "qa-poll-visibility066" not in s
p.write_text(s.replace(needle,replace))
