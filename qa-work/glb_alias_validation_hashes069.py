from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=("bob-python/scene_render066.py","bob-android/src/pl/localagent/ai/SceneRender066.java","bob-android/src/pl/localagent/ai/PngAlpha056.java","bob-python/png_alpha056.py","bob-python/glb_alias_validation_fixture069.py","bob-python/tests/scene_alias_reference069.py","bob-python/tests/test_glb_alias_validation069.py","bob-python/browser_glb_alias_validation069.py","bob-android/TestGlbAliasValidation069.java","qa-work/android_glb_alias_validation069.py","qa-work/run_glb_alias_validation069.sh",".github/workflows/bob-glb-alias-validation069.yml")
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
