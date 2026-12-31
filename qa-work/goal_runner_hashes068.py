import hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
paths=['bob-python/goal_contract068.py','bob-python/goal_runner068.py','bob-python/goal_flow068.py','bob-python/tests/test_goal_recovery068.py','bob-python/goal_read_runner068.py','bob-python/natural_read_plan066.py','bob-python/tests/test_goal_runner068.py','bob-android/src/pl/localagent/ai/GoalContract068.java','bob-android/src/pl/localagent/ai/GoalRunner068.java','bob-android/src/pl/localagent/ai/GoalFlow068.java','bob-android/src/pl/localagent/ai/GoalReadRunner068.java','bob-android/src/pl/localagent/ai/NaturalReadPlan066.java','bob-android/TestGoalRunner068.java','qa-work/run_goal_runner068.sh','.github/workflows/bob-goal-runner068.yml']
for file in paths:print(hashlib.sha256((root/file).read_bytes()).hexdigest(),file)
