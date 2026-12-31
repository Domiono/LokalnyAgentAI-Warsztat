from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-android/src/pl/localagent/ai/ChatMedia.java', 'bob-android/src/pl/localagent/ai/PreviewBudget059.java', 'bob-android/src/pl/localagent/ai/ChatAppendReuse065.java', 'bob-android/src/pl/localagent/ai/ChatMixedAppend068.java', 'bob-android/TestMixedAppend068.java', 'qa-work/inject_mixed_chat068.py', 'qa-work/android_mixed_chat068.py', 'qa-work/run_mixed_chat068.sh', 'qa-work/run_parser_init066.sh', '.github/workflows/bob-mixed-chat068.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
