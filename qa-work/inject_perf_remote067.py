"""Grouped disposable QA: remote binary and snapshot cases, separate per-case markers/ports."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text()
needle='        if(!busy)ghStartup();'
replace='''        if(new File(getFilesDir(),"qa-remote-media067").isFile()||new File(getFilesDir(),"qa-artifact-snapshot067").isFile()){
            job("QA warsztat",()->{
                final int qaPort=new File(getFilesDir(),"qa-artifact-snapshot067").isFile()?39868:39867;
                ghSession=new GitHubControl("Example","Workshop",new GitHubControl.Transport(){
                    public byte[] artifactZip(String path)throws Exception{
                        if(!path.equals("/repos/Example/Workshop/actions/artifacts/52/zip")&&!path.equals("/repos/Example/Workshop/actions/artifacts/53/zip"))throw new IOException("QA unexpected artifact");
                        HttpURLConnection c=(HttpURLConnection)new URL("http://127.0.0.1:"+qaPort+path).openConnection();
                        c.setRequestMethod("GET");c.setInstanceFollowRedirects(false);c.setConnectTimeout(5000);c.setReadTimeout(10000);
                        try{if(c.getResponseCode()!=200)throw new IOException("QA remote archive unavailable");
                            try(InputStream in=c.getInputStream()){return ArtifactPhoto.readBounded(in,ArtifactPhoto.MAX_ZIP);}
                        }finally{c.disconnect();}
                    }
                    public JSONObject call(String method,String path,JSONObject data)throws Exception{
                        if(!"GET".equals(method)||!path.startsWith("/repos/Example/Workshop"))throw new IOException("QA forbids writes");
                        HttpURLConnection c=(HttpURLConnection)new URL("http://127.0.0.1:"+qaPort+path).openConnection();
                        c.setRequestMethod(method);c.setInstanceFollowRedirects(false);c.setConnectTimeout(5000);c.setReadTimeout(5000);
                        try{if(c.getResponseCode()!=200)throw new IOException("QA network unavailable");
                            try(InputStream in=c.getInputStream()){return new JSONObject(readBounded(in,2000000));}
                        }finally{c.disconnect();}
                    }
                },makeStore());
                // Fixture seed is only an existing synthetic run, never an actual approval/dispatch.
                if(!prefs.getBoolean("qa_perf_remote_seeded067",false)){
                    if(!prefs.edit().putString("chat_repo",ghSession.info().getString("repo")).putString("chat_run","733").putInt("chat_attempts",0).putBoolean("qa_perf_remote_seeded067",true).commit())throw new IOException("QA seed failed");
                }
                chatFlow.restore(ghSession,prefs.getString("chat_repo",""),prefs.getString("chat_run",""),prefs.getInt("chat_attempts",0));
                ui(()->{workshopStatus.setText("QA warsztat gotowy");status.setText("QA warsztat gotowy");showChatStatus("QA warsztat gotowy");refreshChatActions();});
            });
        }else if(!busy)ghStartup();'''
assert s.count(needle)==1 and "qa-remote-media067" not in s
p.write_text(s.replace(needle,replace))
