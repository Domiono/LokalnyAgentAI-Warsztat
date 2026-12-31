from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/project_import_audit065.py', 'bob-python/tests/test_import_audit_scan068.py', 'bob-python/browser_import_audit_scan068.py', 'bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-android/src/pl/localagent/ai/ImportAuditScan068.java', 'bob-android/TestImportAuditScan068.java', 'qa-work/inject_import_audit_scan068.py', 'qa-work/android_import_audit_scan068.py', 'qa-work/run_parser_init066.sh', '.github/workflows/bob-import-audit-scan068.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
