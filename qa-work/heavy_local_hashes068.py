from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/gui.py', 'bob-python/heavy_local068.py', 'bob-python/material_jobs.py', 'bob-python/material_photo.py', 'bob-python/creative_recipe.py', 'bob-python/scene_render066.py', 'bob-python/managed_engine.py', 'bob-python/tests/test_heavy_local068.py', 'bob-python/browser_heavy_local068.py', 'bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-android/src/pl/localagent/ai/HeavyLocalWork068.java', 'qa-work/inject_light_coder067.py', 'qa-work/inject_heavy_local068.py', 'qa-work/android_heavy_local068.py', 'qa-work/run_parser_init066.sh', '.github/workflows/bob-heavy-local068.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
