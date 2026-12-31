from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/chat_agent.py', 'bob-python/tests/test_context_projection068.py', 'bob-python/browser_context_projection068.py', 'bob-android/src/pl/localagent/ai/MainActivity.java', 'bob-android/src/pl/localagent/ai/ChatContextSnapshot068.java', 'bob-android/TestChatContextSnapshot068.java', 'qa-work/inject_light_coder067.py', 'qa-work/inject_context_projection068.py', 'qa-work/android_context_projection068.py', 'qa-work/run_context_projection068.sh', 'qa-work/run_parser_init066.sh', '.github/workflows/bob-context-projection068.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
