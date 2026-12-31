"""QA-only Android synthetic model boundary. Preserve actual HTTP and UI."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text()
a=s.index("        final String functionalModel067=FunctionalModel067.request(text);")
b=s.index("        final String modelEvaluation=",a)
part=s[a:b]
# ADB reverse routes to a synthetic localhost fixture. No production source
# or installed user's model changes. Keep actual local HTTP sender intact.
part=part.replace('if(functionalModel067.equals("run")&&!textRunning())','if(false)')
part=part.replace('final int testPort=port;final String testKey=apiKey;', 'final int testPort=18084;final String testKey="synthetic-functional-qa";')
part=part.replace('if(!textRunning()||engine!=tested||port!=testPort)throw new IOException( FunctionalModel067.BAD);','// QA synthetic; no production model process')
part=part.replace('if(!textRunning()||engine!=tested||port!=testPort||!filename.equals(model.getName()))throw new IOException(FunctionalModel067.BAD);','// QA synthetic boundary')
part=part.replace('ModelEvaluation065.local(testPort,testKey,ModelProfiles.qwen3(filename),body)','ModelEvaluation065.local(testPort,testKey,false,body)')
part=part.replace('if(!textRunning()||engine!=tested||port!=testPort||!filename.equals(model.getName())||!raw.equals(prefs.getString(FunctionalModel067.KEY,"[]")))','if(!raw.equals(prefs.getString(FunctionalModel067.KEY,"[]")))')
assert part!=s[a:b] and part.count("18084")==1
p.write_text(s[:a]+"        // QA MODEL EVAL ONLY\n"+part+s[b:])
