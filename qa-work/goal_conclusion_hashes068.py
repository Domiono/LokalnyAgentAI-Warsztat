from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[1]
PATHS=["bob-python/"+p for p in ("goal_contract068.py","goal_flow068.py","goal_conclusion068.py","goal_runner068.py","goal_read_runner068.py","chat_agent.py","tests/test_goal_conclusion068.py","goal_conclusion_fixture068.py","browser_goal_conclusion068.py","loopback_goal_conclusion068.py")]+["bob-android/src/pl/localagent/ai/"+p+".java" for p in ("GoalContract068","GoalFlow068","GoalConclusion068","GoalRunner068","GoalReadRunner068","MainActivity")]+["bob-android/TestGoalConclusion068.java","qa-work/android_goal_conclusion068.py","qa-work/goal_conclusion_hashes068.py",".github/workflows/bob-goalconclusion068.yml"]
for p in PATHS:print(hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),p)
