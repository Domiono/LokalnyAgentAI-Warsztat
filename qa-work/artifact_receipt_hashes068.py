from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=['bob-python/artifact_receipt068.py','bob-python/tests/test_artifact_receipt068.py','bob-python/goal_contract068.py','bob-python/resize_png055.py','bob-android/src/pl/localagent/ai/ArtifactReceipt068.java','bob-android/src/pl/localagent/ai/GoalContract068.java','bob-android/src/pl/localagent/ai/ResizePng055.java','bob-android/TestArtifactReceipt068.java','qa-work/run_artifact_receipt068.sh','.github/workflows/bob-artifact-receipt068.yml']
for file in files:print(hashlib.sha256((root/file).read_bytes()).hexdigest(),file)
