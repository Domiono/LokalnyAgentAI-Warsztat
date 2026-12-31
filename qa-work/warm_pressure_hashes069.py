from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/managed_engine.py', 'bob-python/model_stop059.py', 'bob-python/chat_agent.py', 'bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-python/warm_pressure069.py', 'bob-python/warm_pressure_fixture069.py', 'bob-python/tests/test_warm_pressure069.py', 'bob-python/browser_warm_pressure069.py', 'qa-work/inject_warm_pressure069.py', 'qa-work/android_warm_pressure069.py', '.github/workflows/bob-warm-pressure069.yml', 'qa-work/inject_coldstart066.py')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
