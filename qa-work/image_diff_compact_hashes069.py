from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('.github/workflows/bob-image-diff-compact069.yml', 'bob-android/ImageDiffReference069.java', 'bob-android/TestImageDiffCompact069.java', 'bob-android/src/pl/localagent/ai/ImageDiff055.java', 'bob-python/browser_image_diff_compact069.py', 'bob-python/image_diff055.py', 'bob-python/image_diff_compact_fixture069.py', 'bob-python/image_palette055.py', 'bob-python/tests/image_diff_reference069.py', 'bob-python/tests/test_image_diff_compact069.py', 'qa-work/android_image_diff_compact069.py', 'qa-work/image_diff_compact_hashes069.py', 'qa-work/run_image_diff_compact069.sh')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
