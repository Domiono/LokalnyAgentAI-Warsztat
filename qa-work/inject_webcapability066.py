"""QA-only public GET fixture, never in release; records exact request count."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/PublicWeb.java"
s=p.read_text();needle="    static Page readPage(String address)throws Exception{"
assert s.count(needle)==1 and "QA WEB CAPABILITY ONLY" not in s
stub=r'''
        // QA WEB CAPABILITY ONLY
        if(System.nanoTime()!=0){
            android.util.Log.i("BobWebCapabilityQA","read "+address);
            if(address.equals("https://example.com/fail"))throw new java.io.IOException("synthetic blocked");
            if(!address.equals("https://example.com/bobqa"))throw new java.io.IOException("Unexpected synthetic address");
            return extractPage(address,"<title>QA</title><p>To jest fikcyjny test odczytu strony. Tylko dane syntetyczne.</p>");
        }
'''
p.write_text(s.replace(needle,needle+stub))
