from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('.github/workflows/bob-obj-compact069.yml', 'bob-android/ObjAuditReference069.java', 'bob-android/TestObjCompact069.java', 'bob-android/src/pl/localagent/ai/ObjAudit059.java', 'bob-python/browser_obj_compact069.py', 'bob-python/obj_audit059.py', 'bob-python/obj_compact_fixture069.py', 'bob-python/tests/obj_audit_reference069.py', 'bob-python/tests/test_obj_compact069.py', 'qa-work/android_obj_compact069.py', 'qa-work/obj_compact_hashes069.py', 'qa-work/run_obj_compact069.sh')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
