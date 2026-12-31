from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/wav_check055.py', 'bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-android/src/pl/localagent/ai/WavCheck055.java', 'bob-android/TestWavStream069.java', 'bob-python/wav_stream_fixture069.py', 'bob-python/tests/test_wav_stream069.py', 'bob-python/browser_wav_stream069.py', 'qa-work/android_wav_stream069.py', 'qa-work/run_wav_stream069.sh', '.github/workflows/bob-wav-stream069.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
