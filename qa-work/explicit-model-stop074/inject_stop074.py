"""Disposable QA only: actual normal synthetic child, bounded wait and unconfirmed-exit probes."""
import os
from pathlib import Path
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1'
p=Path('bob-android/src/pl/localagent/ai/MainActivity.java');s=p.read_text()
def repl(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
a='''            catch(Exception unavailable){model=new File(getFilesDir(),importedSelected072);}
        }'''
repl(a,a+'''
        if(qaStop074()&&!new File(getFilesDir(),"qa-stop-initialized074").isFile()){
            try{File old=new File(getFilesDir(),"model.gguf");if(!old.createNewFile())throw new IOException("unexpected old QA model");
                try(FileOutputStream out=new FileOutputStream(old)){out.write("GGUF-old-synthetic-bytes-never-replaced".getBytes(StandardCharsets.US_ASCII));out.getFD().sync();}
                if(!new File(getFilesDir(),"qa-stop-initialized074").createNewFile())throw new IOException("QA initialized marker");
            }catch(IOException e){throw new RuntimeException(e);}
        }
''')
a='    private long availableRam(){'
repl(a,'''    private volatile Process qaForeign074;
    private boolean qaStop074(){return new File(getFilesDir(),"qa-stop074").isFile();}
    private boolean qaFlag074(String flag){return new File(getFilesDir(),flag).isFile();}
    private long availableRam(){
        if(qaStop074()){
            boolean alive=engine!=null&&engine.isAlive();
            long free=qaFlag074("qa-low074")&&alive?512L*1024L*1024L:5L*1073741824L;
            android.util.Log.i("BobStop074","QA_RAM alive="+alive+" controlled="+free);
            return free;
        }''')
a='        button("Zatrzymaj silnik",v->stopExplicitModel074());'
repl(a,a+'''
        if(qaStop074()){
            button("QA obcy proces start",v->job("QA start procesu kontrolnego",()->{
                if(qaForeign074!=null)throw new IOException("QA already owned");
                qaForeign074=new ProcessBuilder("/system/bin/sleep","600").start();
                if(!qaForeign074.isAlive())throw new IOException("QA foreign not alive");
                android.util.Log.i("BobStop074","QA_FOREIGN_START alive=true");
                ui(()->status.setText("QA proces kontrolny działa."));
            }));
            button("QA obcy proces stop",v->job("QA stop procesu kontrolnego",()->{
                Process owned=qaForeign074;if(owned==null||!owned.isAlive())throw new IOException("QA foreign missing");
                owned.destroy();if(!owned.waitFor(5,java.util.concurrent.TimeUnit.SECONDS)||owned.isAlive())throw new IOException("QA foreign unreaped");
                if(qaForeign074!=owned)throw new IOException("QA foreign identity changed");
                qaForeign074=null;android.util.Log.i("BobStop074","QA_FOREIGN_END alive=false");ui(()->status.setText("QA proces kontrolny zakończony."));
            }));
        }''')
a='''        if(p==null)return;
        p.destroy();
        if(!p.waitFor(5,java.util.concurrent.TimeUnit.SECONDS))'''
b='''        if(p==null)return;
        if(qaStop074()&&p.isAlive()){
            android.util.Log.i("BobStop074","QA_STOP_ENTER exact="+(engine==p)+" worker="+(android.os.Looper.myLooper()!=android.os.Looper.getMainLooper())+" foreign="+(qaForeign074!=null&&qaForeign074.isAlive()));
            if(qaFlag074("qa-fail-stop074")){android.util.Log.i("BobStop074","QA_STOP_UNCONFIRMED alive="+p.isAlive());throw new IOException("QA unconfirmed stop");}
            if(qaFlag074("qa-stop-gate074")){
                android.util.Log.i("BobStop074","QA_STOP_GATE alive="+p.isAlive());
                long end=android.os.SystemClock.elapsedRealtime()+45000L;
                while(!qaFlag074("qa-stop-release074")&&android.os.SystemClock.elapsedRealtime()<end)Thread.sleep(100);
                if(!qaFlag074("qa-stop-release074")||engine!=p||!p.isAlive())throw new IOException("QA stop gate unsafe or timed out");
                android.util.Log.i("BobStop074","QA_STOP_RELEASE alive=true");
            }
        }
        p.destroy();
        if(!p.waitFor(5,java.util.concurrent.TimeUnit.SECONDS))'''
repl(a,b)
a='''        if(engine==p)engine=null;
    }
    private void confirmExplicitModelStop074'''
repl(a,'''        if(engine==p)engine=null;
        if(qaStop074())android.util.Log.i("BobStop074","QA_STOP_END alive="+p.isAlive()+" engine="+(engine==null?"null":"other")+" foreign="+(qaForeign074!=null&&qaForeign074.isAlive()));
    }
    private void confirmExplicitModelStop074''')
a='if(!exe.isFile()||!exe.canExecute())throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");'
repl(a,'if(!qaStop074()&&(!exe.isFile()||!exe.canExecute()))throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");')
a='            ProcessBuilder p=new ProcessBuilder(command);'
repl(a,'            ProcessBuilder p=qaStop074()?new ProcessBuilder("/system/bin/sleep","120"):new ProcessBuilder(command);')
a='            engine=launched;if(startup!=null)startup.bind(launched);'
repl(a,a+'if(qaStop074())android.util.Log.i("BobStop074","QA_SPAWN alive="+launched.isAlive()+" selected="+model.getName());')
a='    private JSONObject request(String url,JSONObject data,boolean local)throws Exception{'
repl(a,a+'''
        if(qaStop074()){
            if(local&&data==null&&url.endsWith("/health")&&engine!=null&&engine.isAlive()){
                android.util.Log.i("BobStop074","QA_HEALTH_OK");return new JSONObject().put("status","ok");
            }
            android.util.Log.i("BobStop074","QA_UNEXPECTED_TRANSPORT");throw new IOException("QA no inference/network");
        }''')
a='    private boolean startupPressure066(StartupPressure066 pressure)throws StartupPressure066.Pressure{'
repl(a,a+'if(qaStop074())return pressure.observe(android.os.SystemClock.elapsedRealtime(),2L*1073741824L,false);')
# Record actual Android callback for stale foreground while stop is waiting.
a='        super.onStop();nativeReadForeground071.revoke();setupForeground072.incrementAndGet();resetBrowserReview071();programEpoch070++;appHidden=true;hiddenSince=idleNow065();if(publicPilotActive070!=null)publicPilotActive070.request();cancelHiddenSetup072();'
repl(a,a+'if(qaStop074())android.util.Log.i("BobStop074","QA_ONSTOP epoch="+setupForeground072.get());')
p.write_text(s)
