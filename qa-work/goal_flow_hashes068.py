"""Exact staged goal workflow source inventory before disposable build injection."""
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[1]
PATHS=["bob-python/"+p for p in ("goal_contract068.py","goal_flow068.py","goal_runner068.py","goal_read_runner068.py","chat_agent.py","research_stop059.py","tests/test_goal_flow068.py","goal_flow_fixture068.py","browser_goal_flow068.py","loopback_goal_flow068.py")]+["bob-android/src/pl/localagent/ai/"+p+".java" for p in ("GoalContract068","GoalFlow068","GoalRunner068","GoalReadRunner068","MainActivity")]+["bob-android/TestGoalFlowParser068.java","qa-work/android_goal_flow068.py","qa-work/goal_flow_hashes068.py",".github/workflows/bob-goalflow-ui068.yml"]
for p in PATHS:print(hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),p)
