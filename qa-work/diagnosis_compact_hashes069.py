from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('.github/workflows/bob-diagnosis-compact069.yml', 'bob-android/DiagnosisEvidenceReference069.java', 'bob-android/DiagnosisProtocolReference069.java', 'bob-android/TestDiagnosisCompact069.java', 'bob-android/src/pl/localagent/ai/DiagnosisEvidence065.java', 'bob-python/browser_diagnosis_compact069.py', 'bob-python/diagnosis_compact_fixture069.py', 'bob-python/diagnosis_evidence065.py', 'bob-python/tests/diagnosis_reference069.py', 'bob-python/tests/test_diagnosis_compact069.py', 'qa-work/android_diagnosis_compact069.py', 'qa-work/diagnosis_compact_hashes069.py', 'qa-work/run_diagnosis_compact069.sh')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
