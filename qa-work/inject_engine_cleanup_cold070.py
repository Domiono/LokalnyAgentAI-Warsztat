"""QA-only cold startup uses real Android sleep process and synthetic health.
No model download, no selected-profile write, no actual inference claim."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text(encoding="utf-8")
def replace(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
old='''        model=new File(getFilesDir(),ModelProfiles.selected(prefs.getString("selected_model",null),prefs.getBoolean("use7b",false)));'''
replace(old,old+'''
        if(qaCold066()){
            try{
                JSONObject saved=new JSONObject();
                for(String key:new String[]{"selected_model","use7b"})if(prefs.contains(key))saved.put(key,prefs.getAll().get(key));
                try(FileOutputStream file=new FileOutputStream(new File(getFilesDir(),"qa-cold-profile-before066.json"))){
                    file.write(saved.toString().getBytes(StandardCharsets.UTF_8));file.getFD().sync();
                }
            }catch(Exception e){throw new RuntimeException(e);}
            model=new File(getFilesDir(),"qa-cold-model.gguf");
            try{new FileOutputStream(model).close();}catch(IOException e){throw new RuntimeException(e);}
        }
''')
old='''    private long availableRam(){'''
replace(old,'''    private boolean qaCold066(){return new File(getFilesDir(),"qa-coldstart066").isFile();}
    private int qaPressureSamples066;
    private long availableRam(){if(qaCold066())return 5L*1073741824L;''')
old='''            if(!exe.isFile()||!exe.canExecute())throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");'''
replace(old,'''            if(!qaCold066()&&(!exe.isFile()||!exe.canExecute()))throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");''')
old='''            ProcessBuilder p=new ProcessBuilder(command);'''
replace(old,'''            ProcessBuilder p=qaCold066()?new ProcessBuilder("/system/bin/sleep","120"):new ProcessBuilder(command);''')
old='''            engine=launched;if(startup!=null)startup.bind(launched);'''
replace(old,old+'''
            if(qaCold066()){
                qaPressureSamples066=0;
                android.util.Log.i("BobColdQA","spawn alive="+launched.isAlive());
                try(FileOutputStream f=new FileOutputStream(new File(getFilesDir(),"qa-coldspawn066"))){f.write(1);}
            }
''')
old='''            final String message=stopped;final JSONObject marker=new JSONObject().put("kind",ModelStop059.KIND);'''
replace(old,'''            if(qaCold066())android.util.Log.i("BobColdQA","stopped engine="+(engine==null?"null":engine.isAlive()));
'''+old)
old='''    private JSONObject request(String url,JSONObject data,boolean local)throws Exception{'''
replace(old,old+'''
        if(qaCold066()&&local){
            if(url.endsWith("/health")){
                if(!new File(getFilesDir(),"qa-coldready066").isFile()||engine==null||!engine.isAlive())throw new IOException("QA still loading");
                return new JSONObject().put("status","ok");
            }
            if(url.endsWith("/apply-template"))return new JSONObject().put("prompt","QA");
            if(url.endsWith("/tokenize"))return new JSONObject().put("tokens",new JSONArray().put(1));
            if(url.endsWith("/v1/chat/completions")){
                if(data.toString().contains("Pierwszy tekst testowy"))throw new IOException("Interrupted prompt leaked into model");
                android.util.Log.i("BobColdQA","completion");
                return new JSONObject().put("choices",new JSONArray().put(new JSONObject().put("finish_reason","stop").put("message",new JSONObject().put("content","QA gotowa odpowiedź bez przerwanego kontekstu."))));
            }
            throw new IOException("QA prohibits all other localhost requests");
        }''')
old='''    private boolean startupPressure066(StartupPressure066 pressure)throws StartupPressure066.Pressure{'''
replace(old,old+'''
        if(qaCold066()){
            boolean sustained=new File(getFilesDir(),"qa-pressure-sustained066").isFile();
            boolean transientMode=new File(getFilesDir(),"qa-pressure-transient066").isFile();
            boolean low=sustained||(transientMode&&qaPressureSamples066==0);
            qaPressureSamples066++;
            android.util.Log.i("BobColdQA","pressure sample="+qaPressureSamples066+" low="+low);
            return pressure.observe(android.os.SystemClock.elapsedRealtime(),low?128L*1024*1024:2L*1073741824L,low);
        }''')
old='''            showChatStatus(pressure.getMessage());throw pressure;'''
replace(old,'''            if(qaCold066())android.util.Log.i("BobColdQA","pressure stopped engine="+(engine==null?"null":engine.isAlive()));
'''+old)
p.write_text(s,encoding="utf-8")
