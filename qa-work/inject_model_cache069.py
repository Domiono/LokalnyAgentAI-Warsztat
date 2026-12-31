"""QA-only verify the real production args before fake native model process."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text()
needle='            ProcessBuilder p=qaCold066()?new ProcessBuilder("/system/bin/sleep","120"):new ProcessBuilder(command);'
assert s.count(needle)==1 and "optional-cache-mib=0" not in s
s=s.replace(needle,'''            if(qaCold066()){
                int cache=command.indexOf("--cache-ram");
                if(Collections.frequency(command,"--cache-ram")!=1||cache<0||!"0".equals(command.get(cache+1))||
                   !"1".equals(command.get(command.indexOf("--parallel")+1))||command.contains("--no-cache-prompt")||command.contains("--cache-reuse")||
                   !"3072".equals(command.get(command.indexOf("-c")+1)))throw new IOException("QA unexpected model cache policy");
                android.util.Log.i("BobColdQA","optional-cache-mib=0");
            }
'''+needle)
p.write_text(s)
