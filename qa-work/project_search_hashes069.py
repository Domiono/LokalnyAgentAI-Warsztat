from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=("bob-python/agent.py","bob-android/src/pl/localagent/ai/MainActivity.java","bob-android/src/pl/localagent/ai/SearchText069.java","bob-android/src/pl/localagent/ai/ImportAuditScan068.java","bob-python/project_search_fixture069.py","bob-python/tests/project_search_reference069.py","bob-python/tests/test_project_search069.py","bob-python/browser_project_search069.py","qa-work/android_project_search069.py","qa-work/inject_project_search069.py",".github/workflows/bob-project-search069.yml")
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
