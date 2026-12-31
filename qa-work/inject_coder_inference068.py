"""QA-only: synthetic blocking completion waits on its real owned sleep child."""
import os,sys
from pathlib import Path
assert os.environ.get('BOB_TEST_ONLY')=='1' and sys.argv[1:]==['--test-only']
p=Path(__file__).resolve().parents[1]/'bob-android/src/pl/localagent/ai/MainActivity.java';s=p.read_text()
n='''                    android.util.Log.i("BobLightQA","edit example.py");'''
assert s.count(n)==1 and 'qaLight067()' in s and 'private JSONObject requestUncancelled068' in s
s=s.replace(n,'''                    if(new File(getFilesDir(),"qa-coder-inference-block068").isFile()){
                        Process owner=engine;android.util.Log.i("BobLightQA","blocked coder actual child="+owner.isAlive());
                        owner.waitFor();android.util.Log.i("BobLightQA","blocked child exited="+!owner.isAlive());
                        throw new IOException("QA actual blocked child terminated");
                    }
'''+n)
p.write_text(s)
