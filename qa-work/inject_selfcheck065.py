"""QA-only one intentional fault in the disposable Android smoke-test build."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/Units058.java"
s=p.read_text()
needle="static String run(String text){"
assert s.count(needle)==1 and "QA SELFTEST ONLY" not in s
# Every real smoke suite calls the first unit conversion once. Return a
# deliberately incorrect response on the second suite only.
p.write_text(s.replace(needle,"static int selfcheckCalls=0;\n "+needle+
 '/* QA SELFTEST ONLY */if("Przelicz 72 km/h na m/s".equals(text)&&++selfcheckCalls==2)return "synthetic QA bad result";'))
