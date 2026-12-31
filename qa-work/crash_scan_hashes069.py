from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/crash_compare062.py', 'bob-android/src/pl/localagent/ai/CrashCompare062.java', 'bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-python/crash_scan_fixture069.py', 'bob-python/tests/crash_compare_reference069.py', 'bob-python/tests/test_crash_scan069.py', 'bob-python/browser_crash_scan069.py', 'bob-android/TestCrashScan069.java', 'bob-android/CrashCompareReference069.java', 'qa-work/run_crash_scan069.sh', 'qa-work/android_crash_scan069.py', '.github/workflows/bob-crash-scan069.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
