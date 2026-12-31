"""Synthetic fixture for direct released 0.59/0.67 -> 0.68. No user data."""
from migration_fixture065 import (FILES,COMMON_KEYS,EXTRA_KEYS,SEED_COMMON,SEED_EXTRA,
                                   VERIFY_COMMON,VERIFY_EXTRA)
BASELINES={59:"b85d27c08964e977de19f735b5fcadf8be6036cf",67:"2675e634cbecd6291ad12530cecde24114d9f43f"}
# Legacy catalogs are explicit: current 0.68 catalog is independently gated.
CATALOG=(("Pokaz polecenia 0.65","Wybierz temat nowych poleceń Boba 0.65."),
         ("Pokaz polecenia 0.65 rozmowa","Wróć do programu koszt.html"))
def seed(version):
 assert version in BASELINES
 return SEED_COMMON+(SEED_EXTRA if version==67 else ())
def verify(version):
 assert version in BASELINES
 return VERIFY_COMMON+(VERIFY_EXTRA if version==67 else ())+CATALOG
def keys(version):
 assert version in BASELINES
 return COMMON_KEYS+(EXTRA_KEYS if version==67 else ())
# The new 0.68-only goal is created after legacy files/checkpoint are verified.
GOAL_FILE="Goal.csv"
GOAL_BYTES=b"Price,Count\n2,3\n5,7\n"
GOAL_REQUEST="Sprawdz pliki Goal.csv i probe.json"
GOAL_EXPECTED="2/2 ma odczyt"
GOAL_KEYS=("local_goal_checkpoint068","goal_flow_scope068")
def goal_checkpoint(options):
 import json
 values=tuple(options[k] for k in GOAL_KEYS)
 checkpoint,scope=map(json.loads,values)
 assert checkpoint["phase"]=="done" and checkpoint["next"]==2
 assert len(checkpoint["ids"])==len(checkpoint["reports"])==2
 assert checkpoint["plan_sha"]==scope["plan_sha068"]
 assert checkpoint["project"]==scope["project"]
 return values

def assert_after_goal(before,after):
 # Existing releases retain at most 40 messages; normal newly appended
 # turns can evict oldest rows. Migration startup above must be exact.
 assert len(after[1])==min(40,len(before[1])+2)
 retained=before[1][-38:]
 assert after[1][:-2]==retained
 ids={r[0] for r in retained}
 assert [r for r in after[2] if r[0] in ids]==[r for r in before[2] if r[0] in ids]
 assert after[1][-2][1:]==("user","Wznow plan") and GOAL_EXPECTED in after[1][-1][2]
