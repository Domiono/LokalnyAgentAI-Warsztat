from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=("bob-python/chat_agent.py","bob-python/gui.py","bob-python/scene_render066.py","bob-python/media_result069.py","bob-android/src/pl/localagent/ai/ChatMedia.java","bob-android/TestPreviewPersist069.java","bob-python/tests/test_binary_result069.py","bob-python/browser_binary_result069.py","qa-work/android_binary_result069.py","qa-work/run_binary_result069.sh",".github/workflows/bob-binary-result069.yml")
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
