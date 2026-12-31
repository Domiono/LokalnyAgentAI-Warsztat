from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[1]
files=('bob-python/gui.py', 'bob-python/chat_agent.py', 'bob-python/png_info052.py', 'bob-python/large_preview_fixture068.py', 'bob-python/tests/test_large_preview068.py', 'bob-python/browser_large_preview068.py', 'bob-python/browser_lazy_archive066.py', 'bob-python/browser_photoreopen054.py', 'bob-python/browser_modelreopen054.py', '.github/workflows/bob-large-preview068.yml')
for path in files:print(hashlib.sha256((root/path).read_bytes()).hexdigest(),path)
