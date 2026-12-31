from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/zip_compare058.py', 'bob-android/src/pl/localagent/ai/ZipCompare058.java', 'bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-python/zip_compare_fixture069.py', 'bob-python/tests/zip_compare_reference069.py', 'bob-python/tests/test_zip_compare069.py', 'bob-python/browser_zip_compare069.py', 'bob-android/TestZipCompare069.java', 'bob-android/ZipCompareReference069.java', 'qa-work/run_zip_compare069.sh', 'qa-work/android_zip_compare069.py', '.github/workflows/bob-zip-compare069.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
