"""QA-only warm synthetic OS samples around the real Activity child lifecycle."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text()
needle='    private boolean admitWarmConversation069()throws Exception{'
assert s.count(needle)==1 and "QA warm held prompt" not in s
s=s.replace(needle,needle+'\n        if(qaCold066())qaPressureSamples066=0;')
needle='''            final String message=reason;final JSONObject marker=new JSONObject().put("kind",ModelStop059.KIND);'''
assert s.count(needle)==1
s=s.replace(needle,'''            if(qaCold066())android.util.Log.i("BobColdQA","warm pressure stopped engine="+(engine==null?"null":engine.isAlive()));
'''+needle)
needle='''                if(data.toString().contains("Pierwszy tekst testowy"))throw new IOException("Interrupted prompt leaked into model");'''
assert s.count(needle)==1
s=s.replace(needle,needle+'''
                if(data.toString().contains("nieprzekazany tekst testowy"))throw new IOException("QA warm held prompt leaked into model");
''')
p.write_text(s)
