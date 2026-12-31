"""QA-only after inject_coldstart066.py, never release. Real TERM-resistant process, not an actual LLM."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
replace('ProcessBuilder p=qaCold066()?new ProcessBuilder("/system/bin/sleep","120"):new ProcessBuilder(command);',
'''ProcessBuilder p=qaCold066()?new ProcessBuilder("/system/bin/sh","-c","trap '' TERM; echo QA_ENGINE_READY; exec sleep 120"):new ProcessBuilder(command);''')
replace('''            StartupPressure066 pressure=new StartupPressure066();''','''            if(qaCold066()&&new File(getFilesDir(),"qa-enginecleanup-fail070").isFile()){
                long deadline=android.os.SystemClock.elapsedRealtime()+3000;boolean ready=false;
                while(android.os.SystemClock.elapsedRealtime()<deadline){
                    File log=new File(getCacheDir(),"engine.log");
                    if(log.isFile()&&new String(java.nio.file.Files.readAllBytes(log.toPath()),StandardCharsets.UTF_8).contains("QA_ENGINE_READY")){ready=true;break;}
                    Thread.sleep(25);
                }
                if(!ready||!launched.isAlive())throw new IOException("QA child setup failed");
                android.util.Log.i("BobCleanupQA","forced generic startup failure");
                throw new ConversationFailure070.Unavailable("QA start nieudany.");
            }
            StartupPressure066 pressure=new StartupPressure066();''')
replace('''            try{reapFailedEngine070();}
            catch(IOException|RuntimeException cleanup)''','''            java.lang.Process qaFailed070=engine;
            try{reapFailedEngine070();if(qaCold066()&&qaFailed070!=null)android.util.Log.i("BobCleanupQA","generic owner alive="+qaFailed070.isAlive()+" engine="+(engine==null?"null":"present"));}
            catch(IOException|RuntimeException cleanup)''')
replace('''        if(EngineCleanup070.deadOwner(owner,engine)){''','''        if(qaCold066()&&new File(getFilesDir(),"qa-enginecleanup-dead070").isFile()){
            if(!owner.isAlive())throw new IOException("QA expected previously live model");
            // Inject an actual child exit before the unmodified dead-owner guard.
            owner.destroyForcibly();if(!owner.waitFor(3,java.util.concurrent.TimeUnit.SECONDS))throw new IOException("QA child not reaped");
            android.util.Log.i("BobCleanupQA","actual dead owner retained="+(engine==owner));
        }
        if(EngineCleanup070.deadOwner(owner,engine)){''')
replace('''            engineReady=false;apiKey=null;engine=null;return;
        }
        if(engine!=owner||!engineReady)''','''            engineReady=false;apiKey=null;engine=null;
            if(qaCold066())android.util.Log.i("BobCleanupQA","exact dead owner normalized="+(engine==null&&!engineReady&&apiKey==null));
            return;
        }
        if(engine!=owner||!engineReady)''')
p.write_text(s)
