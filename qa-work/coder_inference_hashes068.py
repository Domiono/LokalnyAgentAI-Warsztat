from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=['bob-python/agent.py','bob-python/managed_engine.py','bob-python/model_stop059.py','bob-python/tests/test_coder_inference068.py','bob-python/qa_coder_inference_engine068.py','bob-python/browser_coder_inference068.py','bob-python/goal_flow068.py','bob-python/goal_runner068.py','bob-android/src/pl/localagent/ai/MainActivity.java','bob-android/src/pl/localagent/ai/ModelStop059.java','qa-work/inject_light_coder067.py','qa-work/inject_coder_inference068.py','qa-work/android_coder_inference068.py','.github/workflows/bob-coder-inference068.yml']
for file in files:print(hashlib.sha256((root/file).read_bytes()).hexdigest(),file)
