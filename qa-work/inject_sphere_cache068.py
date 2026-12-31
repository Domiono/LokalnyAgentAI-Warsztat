"""QA-only add standalone native test class; no production route changes."""
import os,sys,shutil
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1]
shutil.copy2(root/"bob-android/TestSphereCache068.java",root/"bob-android/src/pl/localagent/ai/TestSphereCache068.java")
