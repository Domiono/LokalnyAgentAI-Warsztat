"""Exact checked-out production/test input SHA before disposable injection."""
from pathlib import Path
import hashlib,os
root=Path(__file__).resolve().parents[1]
paths=[
 "bob-python/managed_engine.py","bob-python/model_stop059.py","bob-python/startup_deadline067.py","bob-python/tests/test_warm_recovery067.py","bob-python/browser_warm_recovery067.py",
 "bob-android/src/pl/localagent/ai/MainActivity.java","bob-android/src/pl/localagent/ai/StartupDeadline067.java","bob-android/src/pl/localagent/ai/StartupCancel066.java","bob-android/src/pl/localagent/ai/ModelStop059.java","bob-android/AndroidManifest.xml","bob-android/build-unsigned.sh",
 "qa-work/inject_coldstart066.py","qa-work/inject_warm_recovery067.py","qa-work/android_warm_recovery067.py","qa-work/android_perf_evidence066.py","qa-work/android_controls.py","qa-work/android_input065.py","qa-work/run_coldstart066.sh","qa-work/run_parser_init066.sh","bob-android/TestParserInit066.java",
 "qa-work/warm_recovery_hashes067.py",".github/workflows/bob-warm-recovery067.yml"
]
print("commit",os.getenv("GITHUB_SHA","local"),flush=True)
for path in sorted(paths):
 p=root/path;assert p.is_file(),path
 print(hashlib.sha256(p.read_bytes()).hexdigest(),path,flush=True)
