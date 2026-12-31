from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('.github/workflows/bob-godot-refs069.yml', 'bob-android/GodotRefsReference069.java', 'bob-android/TestGodotRefs069.java', 'bob-android/src/pl/localagent/ai/GodotMissing055.java', 'bob-python/browser_godot_refs069.py', 'bob-python/godot_missing055.py', 'bob-python/godot_refs_fixture069.py', 'bob-python/tests/godot_refs_reference069.py', 'bob-python/tests/test_godot_refs069.py', 'qa-work/android_godot_refs069.py', 'qa-work/godot_refs_hashes069.py', 'qa-work/run_godot_refs069.sh')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
