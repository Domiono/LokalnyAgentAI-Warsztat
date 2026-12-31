"""After inject_coldstart066: synthetic transient/stale health of real child."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text()
needle='''    private int qaPressureSamples066;'''
replacement=needle+'''
    private int qaWarmSpawn067,qaWarmMiss067;'''
assert s.count(needle)==1 and "qa-warm-stale067" not in s;s=s.replace(needle,replacement)
needle='''                qaPressureSamples066=0;'''
replacement=needle+'''
                qaWarmSpawn067++;'''
assert s.count(needle)==1;s=s.replace(needle,replacement)
needle='''            if(url.endsWith("/health")){
                if(!new File(getFilesDir(),"qa-coldready066").isFile()'''
replacement='''            if(url.endsWith("/health")){
                if(new File(getFilesDir(),"qa-warm-transient067").isFile()&&qaWarmMiss067++==0){
                    android.util.Log.i("BobColdQA","warm transient missed");throw new IOException("QA transient");
                }
                if(new File(getFilesDir(),"qa-warm-stale067").isFile()&&qaWarmSpawn067==1){
                    android.util.Log.i("BobColdQA","warm stale missed");throw new IOException("QA stale");
                }
                if(!new File(getFilesDir(),"qa-coldready066").isFile()'''
assert s.count(needle)==1;s=s.replace(needle,replacement)
p.write_text(s)
