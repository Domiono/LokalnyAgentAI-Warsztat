from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/gui.py','bob-python/managed_engine.py','bob-python/model_stop059.py','bob-python/tests/test_coder_prepare_cancel067.py','bob-python/browser_coder_prepare_cancel067.py','bob-android/src/pl/localagent/ai/MainActivity.java','bob-android/src/pl/localagent/ai/StartupCancel066.java','qa-work/inject_light_coder067.py','qa-work/inject_coder_prepare_cancel067.py','qa-work/android_coder_prepare_cancel067.py','qa-work/run_light_coder067.sh','qa-work/run_parser_init066.sh','.github/workflows/bob-coder-prepare067.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
