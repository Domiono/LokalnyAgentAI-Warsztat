from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/managed_engine.py', 'bob-python/launch.py', 'bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-python/tests/test_model_cache069.py', 'bob-python/browser_model_cache069.py', 'qa-work/inject_model_cache069.py', 'qa-work/android_model_cache069.py', '.github/workflows/bob-model-cache069.yml', 'qa-work/inject_coldstart066.py', 'qa-work/inject_warm_recovery067.py')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
