from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('.github/workflows/bob-webp-stream069.yml', 'bob-android/TestWebpStream069.java', 'bob-android/WebpStreamReference069.java', 'bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-android/src/pl/localagent/ai/WebpInfo059.java', 'bob-python/browser_webp_stream069.py', 'bob-python/tests/test_webp_stream069.py', 'bob-python/tests/webp_stream_reference069.py', 'bob-python/webp_info059.py', 'bob-python/webp_stream_fixture069.py', 'qa-work/android_webp_stream069.py', 'qa-work/run_webp_stream069.sh', 'qa-work/webp_stream_hashes069.py')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
