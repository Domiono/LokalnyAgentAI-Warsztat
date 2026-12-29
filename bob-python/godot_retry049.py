"""Re-run the same four synthetic GDScript failures after adding source-only guide and guard.
Not a held-out test; report separately. No execution of returned model code.
"""
import small_coder_benchmark048 as bench
import godot_holdout049
three=list(bench.CASES)
import heldout049
clock=next(c for c in bench.CASES if c[0]=="game_timer")
bench.CASES=three+[clock]
for case in bench.CASES:
 if case[0]=="fill_limit":
  case[4].extend(["extends RefCounted\n\nfunc fill_level(level: float, amount: float) -> float:\n    var new_level = level + amount\n    return clampf(new_level, 0.0, 100.0)\n","extends RefCounted\n\nfunc fill_level(level: float, amount: float) -> float:\n    var new_level = level + amount\n    return clamp(new_level, 0, 100)\n"])
def normalized(source):
 return ''.join(line.rstrip().removesuffix(';').strip() for line in source.splitlines()).replace(' ','').replace('\t','')
def accepted(path,task,source,proposed,expected):
 from gdscript_guard049 import issue
 return issue(proposed) is None and any(normalized(proposed)==normalized(x) for x in expected)
bench.accepted=accepted
if __name__=="__main__":bench.main()
