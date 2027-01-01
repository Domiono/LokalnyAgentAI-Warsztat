"""QA-only exact source hooks: synthetic GGUF headers and real no-model sleep child."""
import os
from pathlib import Path
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1'
root=Path('bob-android/src/pl/localagent/ai');p=root/'MainActivity.java';s=p.read_text()
def repl(a,b):
 global s
 assert s.count(a)==1,a;s=s.replace(a,b)
a='''            catch(Exception unavailable){model=new File(getFilesDir(),importedSelected072);}
        }'''
repl(a,a+'''
        if(qaImport072()&&!new File(getFilesDir(),"qa-import-initialized072").isFile()){
            try{File old=new File(getFilesDir(),"model.gguf");if(!old.createNewFile())throw new IOException("unexpected old QA model");
                try(FileOutputStream out=new FileOutputStream(old)){out.write("GGUF-old-synthetic-bytes-never-replaced".getBytes(StandardCharsets.US_ASCII));out.getFD().sync();}
                if(!new File(getFilesDir(),"qa-import-initialized072").createNewFile())throw new IOException("QA initialized marker");
            }catch(IOException e){throw new RuntimeException(e);}
        }
''')
a='    private long availableRam(){'
repl(a,'''    private boolean qaImport072(){return new File(getFilesDir(),"qa-import072").isFile();}
    private long availableRam(){if(qaImport072())return 5L*1073741824L;''')
a='if(!exe.isFile()||!exe.canExecute())throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");'
repl(a,'if(!qaImport072()&&(!exe.isFile()||!exe.canExecute()))throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");')
a='            ProcessBuilder p=new ProcessBuilder(command);'
repl(a,'            ProcessBuilder p=qaImport072()?new ProcessBuilder("/system/bin/sleep","120"):new ProcessBuilder(command);')
a='            engine=launched;if(startup!=null)startup.bind(launched);'
repl(a,a+'if(qaImport072())android.util.Log.i("BobImport072","QA_SPAWN alive="+launched.isAlive()+" imported="+SafeModelImport072.named(model.getName()));')
a='    private JSONObject request(String url,JSONObject data,boolean local)throws Exception{'
repl(a,a+'''
        if(qaImport072()){
            if(local&&data==null&&url.endsWith("/health")){
                if(!new File(getFilesDir(),"qa-import-ready072").isFile()||engine==null||!engine.isAlive())throw new IOException("QA not ready");
                android.util.Log.i("BobImport072","QA_HEALTH_OK");return new JSONObject().put("status","ok");
            }
            android.util.Log.i("BobImport072","QA_UNEXPECTED_TRANSPORT");throw new IOException("QA no inference/network");
        }''')
a='    private boolean startupPressure066(StartupPressure066 pressure)throws StartupPressure066.Pressure{'
repl(a,a+'if(qaImport072())return pressure.observe(android.os.SystemClock.elapsedRealtime(),2L*1073741824L,false);')
a='            StartupDeadline067 deadline=new StartupDeadline067();'
repl(a,'            StartupDeadline067 deadline=qaImport072()&&new File(getFilesDir(),"qa-import-fail-health072").isFile()?new StartupDeadline067(900):new StartupDeadline067();')
a='            ticket.check();if(!Arrays.equals(stamp,importStamp072(uri)))throw new IOException("Źródło importu zmieniło metadane.");'
repl(a,'''            if(qaImport072()&&new File(getFilesDir(),"qa-import-hold-stage072").isFile()){android.util.Log.i("BobImport072","QA_STAGED");Thread.sleep(15000);}
'''+a)
a='            pendingImportCandidate072=null;ticket.finish();setupStartup072=null;startupGeneration066=null;'
repl(a,'            if(qaImport072())android.util.Log.i("BobImport072","QA_IMPORT_FINISHED selected="+selected+" engine="+(engine==null?"null":engine.isAlive()));\n'+a)
a='                showChatStatus("Model zwolniony z RAM-u. Uruchomię go przy kolejnej wiadomości.");'
repl(a,'                if(qaImport072())android.util.Log.i("BobImport072","QA_IDLE_RELEASE engine="+(engine==null?"null":engine.isAlive()));\n'+a)
# Open system file picker at Downloads if honored; all selection remains actual UI.
a='Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("*/*");i.addCategory(Intent.CATEGORY_OPENABLE);startActivityForResult(i,PICK_MODEL);'
assert s.count(a)==1
s=s.replace(a,'Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);if(qaImport072())i.putExtra(DocumentsContract.EXTRA_INITIAL_URI,DocumentsContract.buildDocumentUri("com.android.externalstorage.documents","primary:Download"));i.setType("*/*");i.addCategory(Intent.CATEGORY_OPENABLE);startActivityForResult(i,PICK_MODEL);')
p.write_text(s)
p=root/'JournaledModelImport073.java';s=p.read_text()
a='if(n-last>=CHECKPOINT){checkpoint(sink,n,h);last=n;}'
b=a+'if(n==CHECKPOINT&&new File(root,"qa-import-hold-checkpoint073").isFile()){android.util.Log.i("BobImport072","QA_COMMITTED_CHECKPOINT");Thread.sleep(15000);}'
assert s.count(a)==1;s=s.replace(a,b)
a='if(progress!=null)progress.bytes(n,expected);'
b=a+'if(n==k&&new File(root,"qa-import-hold-copy072").isFile()){android.util.Log.i("BobImport072","QA_COPY_FIRST");Thread.sleep(15000);}'
assert s.count(a)==1;s=s.replace(a,b);p.write_text(s)
p=root/'MainActivity.java';s=p.read_text()
a='                    session.beforeActivation(own);'
b=a+'if(qaImport072()&&new File(getFilesDir(),"qa-import-hold-activation073").isFile()){android.util.Log.i("BobImport072","QA_ACTIVATION_POSSIBLE");Thread.sleep(15000);}'
assert s.count(a)==1;s=s.replace(a,b);p.write_text(s)
