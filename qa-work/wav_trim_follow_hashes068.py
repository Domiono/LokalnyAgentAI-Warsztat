from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[1]
PATHS=["bob-python/"+p for p in ("goal_contract068.py","goal_flow068.py","wav_trim_follow068.py","wav_trim057.py","wav_check055.py","artifact_receipt068.py","derived_goal068.py","chat_agent.py","tests/test_wav_trim_follow068.py","wav_trim_follow_fixture068.py","browser_wav_trim_follow068.py","loopback_wav_trim_follow068.py")]+["bob-android/src/pl/localagent/ai/"+p+".java" for p in ("GoalContract068","GoalFlow068","WavTrimFollow068","WavTrim057","WavCheck055","ArtifactReceipt068","DerivedGoal068","MainActivity")]+["bob-android/TestWavTrimFollow068.java","qa-work/android_wav_trim_follow068.py","qa-work/wav_trim_follow_hashes068.py",".github/workflows/bob-wavtrimfollow068.yml"]
for p in PATHS:print(hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),p)
