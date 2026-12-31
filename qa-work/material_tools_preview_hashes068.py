from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-android/src/pl/localagent/ai/MaterialToolsPreview068.java', 'bob-android/src/pl/localagent/ai/PreviewBudget059.java', 'bob-android/src/pl/localagent/ai/MaterialEngine.java', 'bob-android/TestMaterialToolsPreview068.java', 'qa-work/inject_material_tools_preview068.py', 'qa-work/android_material_tools_preview068.py', 'qa-work/run_material_tools_preview068.sh', 'qa-work/run_parser_init066.sh', '.github/workflows/bob-material-tools-preview068.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
