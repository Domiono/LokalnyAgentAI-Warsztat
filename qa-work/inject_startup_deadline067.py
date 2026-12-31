"""After inject_coldstart066.py. Scaled startup deadline only for explicit synthetic marker."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text()
needle='            StartupDeadline067 deadline=new StartupDeadline067();'
replace='''            StartupDeadline067 deadline=new File(getFilesDir(),"qa-startupdeadline067").isFile()?new StartupDeadline067(new File(getFilesDir(),"qa-coldready066").isFile()?5000:900):new StartupDeadline067();'''
assert s.count(needle)==1 and "qa-startupdeadline067" not in s
s=s.replace(needle,replace)
needle='''            if(url.endsWith("/health")){
                if(!new File(getFilesDir(),"qa-coldready066").isFile()'''
replace='''            if(url.endsWith("/health")){
                if(new File(getFilesDir(),"qa-startupdeadline067").isFile()&&!new File(getFilesDir(),"qa-coldready066").isFile()){
                    Thread.sleep(400);android.util.Log.i("BobColdQA","deadline delayed health");throw new IOException("QA delayed health");
                }
                if(!new File(getFilesDir(),"qa-coldready066").isFile()'''
assert s.count(needle)==1;s=s.replace(needle,replace)
needle='''            showChatStatus(timeout.getMessage());throw timeout;'''
replace='''            if(new File(getFilesDir(),"qa-startupdeadline067").isFile())android.util.Log.i("BobColdQA","deadline stopped engine="+(engine==null?"null":engine.isAlive()));
            showChatStatus(timeout.getMessage());throw timeout;'''
assert s.count(needle)==1;s=s.replace(needle,replace)
p.write_text(s)
