from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=("bob-python/project_model_save064.py","bob-python/project_model_save_stream069.py","bob-android/src/pl/localagent/ai/MainActivity.java","bob-android/src/pl/localagent/ai/ProjectModelSaveStream069.java","bob-android/src/pl/localagent/ai/ProjectModelSave064.java","bob-android/TestGlbSaveStream069.java","bob-python/glb_save_stream_fixture069.py","bob-python/glb_save_stream_native_fixture069.py","bob-python/tests/test_glb_save_stream069.py","bob-python/browser_glb_save_stream069.py","qa-work/android_glb_save_stream069.py","qa-work/run_glb_save_stream069.sh",".github/workflows/bob-glb-save-stream069.yml")
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
