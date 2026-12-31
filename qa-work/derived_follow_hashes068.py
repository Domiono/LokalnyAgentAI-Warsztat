"""Exact staged source hashes before disposable QA injection."""
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[1]
PATHS=["bob-python/"+p for p in ("goal_contract068.py","artifact_receipt068.py","derived_goal068.py","derived_follow068.py","chat_agent.py","resize_png055.py","tests/test_derived_follow068.py","derived_follow_fixture068.py","browser_derived_follow068.py","loopback_derived_follow068.py")]+["bob-android/src/pl/localagent/ai/"+p+".java" for p in ("GoalContract068","ArtifactReceipt068","DerivedGoal068","DerivedFollow068","MainActivity","ResizePng055")]+["bob-android/TestDerivedFollowParser068.java","qa-work/android_derived_follow068.py","qa-work/derived_follow_hashes068.py",".github/workflows/bob-derived-follow068.yml"]
for p in PATHS:print(hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),p)
