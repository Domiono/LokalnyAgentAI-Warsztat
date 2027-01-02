"""QA-only real Android sleep child, synthetic health and admission. No model weights/inference."""
import os
from pathlib import Path
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1'
p=Path('bob-android/src/pl/localagent/ai/MainActivity.java');s=p.read_text()
def repl(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
a='        model=new File(getFilesDir(),ModelProfiles.selected(prefs.getString("selected_model",null),prefs.getBoolean("use7b",false)));'
repl(a,a+'''
        if(qaSetup072()){
            try{new FileOutputStream(model).close();new FileOutputStream(new File(getFilesDir(),ModelProfiles.BIELIK_SMALL.filename)).close();}
            catch(IOException e){throw new RuntimeException(e);}
        }''')
a='    private long availableRam(){'
repl(a,'''    private boolean qaSetup072(){return new File(getFilesDir(),"qa-setup072").isFile();}
    private final String qaSetupOwner072=java.util.UUID.randomUUID().toString().replace("-","");
    private long availableRam(){if(qaSetup072())return 5L*1073741824L;''')
a='if(!exe.isFile()||!exe.canExecute())throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");'
repl(a,'if(!qaSetup072()&&(!exe.isFile()||!exe.canExecute()))throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");')
a='            ProcessBuilder p=new ProcessBuilder(command);'
repl(a,'            ProcessBuilder p=qaSetup072()?new ProcessBuilder("/system/bin/sleep","120"):new ProcessBuilder(command);')
a='            engine=launched;if(startup!=null)startup.bind(launched);'
repl(a,a+'if(qaSetup072())android.util.Log.i("BobSetup072","QA_SPAWN alive="+launched.isAlive()+" model="+model.getName()+" owner="+qaSetupOwner072);')
a='    private JSONObject request(String url,JSONObject data,boolean local)throws Exception{'
repl(a,a+'''
        if(qaSetup072()){
            if(local&&data==null&&url.endsWith("/health")){
                if(!new File(getFilesDir(),"qa-setup-ready072").isFile()||engine==null||!engine.isAlive())throw new IOException("QA still loading");
                android.util.Log.i("BobSetup072","QA_READY owner="+qaSetupOwner072);return new JSONObject().put("status","ok");
            }
            android.util.Log.i("BobSetup072","QA_UNEXPECTED_TRANSPORT");throw new IOException("QA no inference/network");
        }''')
a='    private boolean startupPressure066(StartupPressure066 pressure)throws StartupPressure066.Pressure{'
repl(a,a+'if(qaSetup072())return pressure.observe(android.os.SystemClock.elapsedRealtime(),2L*1073741824L,false);')
a='            return message;\n        }\n        if(failure!=null)throw failure;return null;'
repl(a,'            if(qaSetup072())android.util.Log.i("BobSetup072","QA_STOPPED engine="+(engine==null?"null":engine.isAlive())+" owner="+qaSetupOwner072);\n'+a)
a='        boolean returning=appHidden;appHidden=false;criticalMemory=false;'
repl(a,a+'if(qaSetup072())android.util.Log.i("BobSetup072","QA_START owner="+qaSetupOwner072);')
a='setupForeground072.incrementAndGet();resetBrowserReview071();programEpoch070++;appHidden=true;'
repl(a,a+'if(qaSetup072())android.util.Log.i("BobSetup072","QA_HOME owner="+qaSetupOwner072);')
a='        super.onTrimMemory(level);'
repl(a,a+'if(qaSetup072())android.util.Log.i("BobSetup072","QA_TRIM level="+level+" hidden="+appHidden+" owner="+qaSetupOwner072);')
a='                showChatStatus("Model zwolniony z RAM-u. Uruchomię go przy kolejnej wiadomości.");'
repl(a,'                if(qaSetup072())android.util.Log.i("BobSetup072","QA_IDLE_RELEASE engine="+(engine==null?"null":engine.isAlive())+" owner="+qaSetupOwner072);\n'+a)
p.write_text(s)
