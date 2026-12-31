from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/chat_agent.py', 'bob-python/pbr_verify054.py', 'bob-python/pbr_sphere059.py', 'bob-python/tests/test_sphere_cache068.py', 'bob-python/browser_sphere_cache068.py', 'bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-android/src/pl/localagent/ai/PbrVerify054.java', 'bob-android/src/pl/localagent/ai/PbrSphere059.java', 'bob-android/TestSphereCache068.java', 'qa-work/inject_sphere_cache068.py', 'qa-work/android_sphere_cache068.py', 'qa-work/run_sphere_cache068.sh', 'qa-work/run_parser_init066.sh', '.github/workflows/bob-sphere-cache068.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
