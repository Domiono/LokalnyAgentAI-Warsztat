"""QA-only bounded slow read simulation inside existing light-coder SHA loop."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text()
needle='if(startupGeneration066!=null)startupGeneration066.check();read+=n;'
assert s.count(needle)==1 and 'qaLight067()' in s
s=s.replace(needle,'''if(startupGeneration066!=null)startupGeneration066.check();
            if(qaLight067()&&new File(getFilesDir(),"qa-coder-prepare-pause067").isFile()){
                android.util.Log.i("BobLightQA","hash started");
                for(int qa=0;qa<300;qa++){Thread.sleep(100);startupGeneration066.check();}
            }
            read+=n;''')
p.write_text(s)
