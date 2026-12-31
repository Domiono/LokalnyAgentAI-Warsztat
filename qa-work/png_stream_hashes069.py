from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=("bob-python/png_alpha056.py","bob-android/src/pl/localagent/ai/PngAlpha056.java","bob-android/TestPngStream069.java","bob-python/png_stream_fixture069.py","bob-python/png_stream_native_fixture069.py","bob-python/tests/png_stream_reference069.py","bob-python/tests/test_png_stream069.py","bob-python/browser_png_stream069.py","qa-work/android_png_stream069.py","qa-work/run_png_stream069.sh",".github/workflows/bob-png-stream069.yml")
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
