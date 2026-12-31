"""QA-only synthetic engine boundary for actual Android idle lifecycle/UI test."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text(encoding="utf-8")
def add(needle,content):
    global s
    assert s.count(needle)==1,needle
    s=s.replace(needle,needle+content)
assert "QA foreground idle only 065" not in s
add('model=new File(getFilesDir(),ModelProfiles.selected(prefs.getString("selected_model",null),prefs.getBoolean("use7b",false)));','''
        // QA foreground idle only 065
        if(qaIdle065()){
            try{
                model=new File(getFilesDir(),ModelProfiles.BIELIK_SMALL.filename);
                try(FileOutputStream f=new FileOutputStream(model)){f.write(new byte[]{1,2,3});}
                rememberSelectedModel(model);
                engine=new ProcessBuilder("/system/bin/sleep","600").start();
                engineReady=true;noteModelUse065();
                android.util.Log.i("BobIdleQA","fixture-start live="+engine.isAlive());
            }catch(IOException e){throw new RuntimeException(e);}
        }
''')
needle='''    private long idleNow065(){return android.os.SystemClock.elapsedRealtime();}'''
new='''    private boolean qaIdle065(){return new File(getFilesDir(),"qa-foregroundidle").isFile();}
    private long idleNow065(){
        if(qaIdle065()){
            try{return Long.parseLong(new String(java.nio.file.Files.readAllBytes(new File(getFilesDir(),"qa-foregroundidle-clock").toPath()),StandardCharsets.UTF_8));}
            catch(Exception e){return 0;}
        }
        return android.os.SystemClock.elapsedRealtime();
    }'''
assert s.count(needle)==1;s=s.replace(needle,new)
needle='''        long delay=idleDelay065();
        if(delay>=0)chatTimer.postDelayed(idleRelease,delay);'''
new='''        long delay=idleDelay065();
        if(qaIdle065()&&delay>250)delay=250;
        if(delay>=0)chatTimer.postDelayed(idleRelease,delay);'''
assert s.count(needle)==1;s=s.replace(needle,new)
needle='''    private void checkIdleRelease(){
        if(closed)return;
        long delay=idleDelay065();'''
add(needle,'''
        if(qaIdle065())android.util.Log.i("BobIdleQA","tick busy="+busy+" live="+textRunning()+" delay="+delay+" now="+idleNow065());
''')
add('        if(engine==p)engine=null;', '''
        if(qaIdle065())android.util.Log.i("BobIdleQA","release confirmed "+!p.isAlive());
''')
add('    private long availableRam(){','''
        if(qaIdle065())return 6L*1024*1024*1024;
''')
needle='''        if(textRunning()){showChatStatus(conversationModelDuringCoding!=null?"Profil programistyczny gotowy.":"Rozmowa gotowa. Napisz wiadomość.");return;}'''
add(needle,'''
        if(qaIdle065()){
            stopEngineAndWait();
            engine=new ProcessBuilder("/system/bin/sleep","600").start();
            engineReady=true;noteModelUse065();
            android.util.Log.i("BobIdleQA","resume-start live="+engine.isAlive());
            return;
        }
''')
add('    private JSONObject request(String url,JSONObject data,boolean local)throws Exception{','''
        if(qaIdle065()&&local){
            if(url.endsWith("/apply-template"))return new JSONObject().put("prompt","QA");
            if(url.endsWith("/tokenize"))return new JSONObject().put("tokens",new JSONArray().put(1));
            if(url.endsWith("/v1/chat/completions")){
                android.util.Log.i("BobIdleQA","completion-start live="+textRunning());
                long end=android.os.SystemClock.elapsedRealtime()+25000;
                while(!new File(getFilesDir(),"qa-foregroundidle-finish").isFile()){
                    if(android.os.SystemClock.elapsedRealtime()>end)throw new IOException("Synthetic inference wait timed out");
                    if(!textRunning())throw new IOException("Synthetic engine stopped during inference");
                    Thread.sleep(100);
                }
                if(!textRunning())throw new IOException("Synthetic engine stopped during inference");
                noteModelUse065();
                android.util.Log.i("BobIdleQA","completion-end live="+textRunning()+" now="+idleNow065());
                return new JSONObject().put("choices",new JSONArray().put(new JSONObject().put("finish_reason","stop").put("message",new JSONObject().put("content","QA odpowiedź rozmowy 065."))));
            }
            throw new IOException("Unexpected synthetic request");
        }
''')
p.write_text(s,encoding="utf-8")
