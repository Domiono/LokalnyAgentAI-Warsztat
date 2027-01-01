"""Disposable synthetic engine only, real Android HTTP through adb reverse; no model/loading mocks in product."""
import os,sys,hashlib
from pathlib import Path
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and sys.argv[1:]==['--test-only']
p=Path('bob-android/src/pl/localagent/ai/MainActivity.java');assert hashlib.sha256(p.read_bytes()).hexdigest()=='1f9f636331924b188caead14e6e4f7ac9e272170de5b9894b0c76879c724bdcf'
s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,a;s=s.replace(a,b)
a='model=new File(getFilesDir(),ModelProfiles.selected(prefs.getString("selected_model",null),prefs.getBoolean("use7b",false)));'
replace(a,a+'''
        if(qaOutput073()){
            try{File chosen=new File(getFilesDir(),ModelProfiles.BIELIK_SMALL.filename);
                if(chosen.createNewFile()){try(FileOutputStream out=new FileOutputStream(chosen)){out.write("GGUF-QA-SYNTHETIC-NOT-MODEL".getBytes(StandardCharsets.US_ASCII));out.getFD().sync();}}
                if(!Arrays.equals(java.nio.file.Files.readAllBytes(chosen.toPath()),"GGUF-QA-SYNTHETIC-NOT-MODEL".getBytes(StandardCharsets.US_ASCII)))throw new IOException("unexpected fixture bytes");
                model=chosen;rememberSelectedModel(model);
            }catch(IOException e){throw new RuntimeException(e);}
        }
''')
a='    private long availableRam(){'
replace(a,'''    private boolean qaOutput073(){return new File(getFilesDir(),"qa-chat-output073").isFile();}
'''+a)
a='            byte[] key=new byte[32];new SecureRandom().nextBytes(key);apiKey=hex(key);'
replace(a,a+'if(qaOutput073()){port=39873;apiKey="qa-output073";}')
a='if(!exe.isFile()||!exe.canExecute())throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");'
replace(a,'if(!qaOutput073()&&(!exe.isFile()||!exe.canExecute()))throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");')
a='            ProcessBuilder p=new ProcessBuilder(command);'
replace(a,'            ProcessBuilder p=qaOutput073()?new ProcessBuilder("/system/bin/sleep","1200"):new ProcessBuilder(command);')
a='            engine=launched;if(startup!=null)startup.bind(launched);'
replace(a,a+'if(qaOutput073())android.util.Log.i("BobOutput073","QA_SPAWN alive="+launched.isAlive());')
a='        boolean returning=appHidden;appHidden=false;criticalMemory=false;'
replace(a,a+'if(qaOutput073())android.util.Log.i("BobOutput073","QA_VISIBLE epoch="+setupForeground072.get()+" return="+returning);')
a='appHidden=true;hiddenSince=idleNow065();'
replace(a,a+'if(qaOutput073())android.util.Log.i("BobOutput073","QA_HIDDEN epoch="+setupForeground072.get());')
a='    private JSONObject requestUncancelled068(String url,JSONObject data,boolean local)throws Exception{'
replace(a,a+'''
        if(qaOutput073()&&(!local||!url.startsWith("http://127.0.0.1:39873/")||!Arrays.asList("/health","/apply-template","/tokenize","/v1/chat/completions").contains(url.substring("http://127.0.0.1:39873".length()))))throw new IOException("QA unexpected transport blocked");
''')
p.write_text(s)
