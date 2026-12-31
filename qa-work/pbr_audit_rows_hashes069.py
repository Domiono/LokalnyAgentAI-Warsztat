from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/png_alpha056.py', 'bob-python/pbr_project_audit062.py', 'bob-android/src/pl/localagent/ai/PngAlpha056.java', 'bob-android/src/pl/localagent/ai/PbrProjectAudit062.java', 'bob-python/pbr_audit_rows_fixture069.py', 'bob-python/tests/png_audit_reference069.py', 'bob-python/tests/pbr_audit_reference069.py', 'bob-python/tests/test_pbr_audit_rows069.py', 'bob-python/browser_pbr_audit_rows069.py', 'bob-android/TestPbrAuditRows069.java', 'bob-android/PbrAuditReference069.java', 'bob-android/PngAuditReference069.java', 'qa-work/run_pbr_audit_rows069.sh', 'qa-work/android_pbr_audit_rows069.py', '.github/workflows/bob-pbr-audit-rows069.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
