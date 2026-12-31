from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/gui.py', 'bob-python/chat_agent.py', 'bob-python/managed_engine.py', 'bob-python/material_jobs.py', 'bob-python/tests/test_chat_admission068.py', 'bob-python/browser_chat_admission068.py', '.github/workflows/bob-chat-admission068.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
