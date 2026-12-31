"""QA-only injection, inert without a private marker on the disposable emulator."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text(encoding="utf-8")
def add(needle,content):
    global s
    assert s.count(needle)==1,needle
    s=s.replace(needle,needle+content)
assert "QA switch only 065" not in s
add('model=new File(getFilesDir(),ModelProfiles.selected(prefs.getString("selected_model",null),prefs.getBoolean("use7b",false)));','''
        // QA switch only 065. Real local sleep process, synthetic model/RAM.
        if(new File(getFilesDir(),"qa-modelswitch").isFile()){
            try{
                model=new File(getFilesDir(),ModelProfiles.BIELIK_SMALL.filename);
                try(FileOutputStream file=new FileOutputStream(model)){file.write(new byte[]{1,2,3});}
                rememberSelectedModel(model);
                engine=new ProcessBuilder("/system/bin/sleep","120").start();
                engineReady=true;
                android.util.Log.i("BobSwitchQA","fixture-start live="+engine.isAlive());
            }catch(IOException e){throw new RuntimeException(e);}
        }
''')
add('    private long availableRam(){','''
        if(new File(getFilesDir(),"qa-modelswitch").isFile()){
            java.lang.Process p=engine;
            boolean live=p!=null&&p.isAlive();
            long gib=1024L*1024*1024;
            long free=new File(getFilesDir(),"qa-modelswitch-low").isFile()?gib/2:live?gib:new File(getFilesDir(),"qa-modelswitch-high").isFile()?6*gib:5*gib;
            android.util.Log.i("BobSwitchQA","ram live="+live+" bytes="+free);
            return free;
        }
''')
add('        if(engine==p)engine=null;', '''
        if(new File(getFilesDir(),"qa-modelswitch").isFile())android.util.Log.i("BobSwitchQA","release confirmed "+!p.isAlive());
''')
add('ModelSwitch065.requireRam(availableRam(),profile.size);','''
            if(new File(getFilesDir(),"qa-modelswitch").isFile()){
                android.util.Log.e("BobSwitchQA","UNEXPECTED NETWORK ACCESS");
                throw new IOException("Unexpected synthetic transfer");
            }
''')
p.write_text(s,encoding="utf-8")
