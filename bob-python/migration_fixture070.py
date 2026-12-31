"""Synthetic fixture for exact released 0.59/0.69 -> 0.70, without user data."""
from migration_fixture068 import (FILES as LEGACY_FILES,COMMON_KEYS,EXTRA_KEYS,SEED_COMMON,SEED_EXTRA,
 VERIFY_COMMON,VERIFY_EXTRA,CATALOG,GOAL_FILE,GOAL_BYTES,GOAL_KEYS,goal_checkpoint)
BASELINES={59:"b85d27c08964e977de19f735b5fcadf8be6036cf",69:"585aa1aca374452701db42b87dd046553fb8e31a"}
FILES={**LEGACY_FILES,GOAL_FILE:GOAL_BYTES}
OLD_GOAL="Sprawdz pliki Goal.csv i probe.json"
OLD_EXPECTED="2/2 ma odczyt"
SHAPE_KEY="goal_workflow_shape068"
SHAPE="Zapamietaj ten sposob"
SHAPE_EXPECTED="Zapamiętałem sprawdzony sposób"
# 0.69 independently verified heterogeneous per-file observations.
GOAL_REQUEST="Podaj skrot kryptograficzny Goal.csv, a dla probe.json liczbe duplikatow kluczy."
GOAL_EXPECTED="2/2 ma odczyt"
def seed(version):
 assert version in BASELINES
 return SEED_COMMON+(SEED_EXTRA+((OLD_GOAL,OLD_EXPECTED),(SHAPE,SHAPE_EXPECTED),(GOAL_REQUEST,GOAL_EXPECTED)) if version==69 else ())
def verify(version):
 assert version in BASELINES
 return ((("Wznow plan",OLD_EXPECTED),) if version==69 else ())+VERIFY_COMMON+(VERIFY_EXTRA if version==69 else ())+CATALOG
def keys(version):
 assert version in BASELINES
 return COMMON_KEYS+(EXTRA_KEYS+GOAL_KEYS+(SHAPE_KEY,) if version==69 else ())
def prior_shape(options):
 import json
 shape=json.loads(options[SHAPE_KEY]);assert shape['version']==1 and len(shape['rows'])==1
 row=shape['rows'][0]
 assert row['types']==['.csv','.json'] and row['mode']=='health'
 assert row['steps']==[[0,'csvstructure'],[1,'json']]
 return options[SHAPE_KEY]
def paired_proof(options):
 import json
 saved=goal_checkpoint(options)
 checkpoint=json.loads(saved[0]);import hashlib
 reports=[r['result']['message'] for r in checkpoint['reports']]
 assert all(r['result']['status']=='verified' for r in checkpoint['reports'])
 assert hashlib.sha256(GOAL_BYTES).hexdigest() in reports[0] and 'Powtórzone klucze w tych samych obiektach JSON: 0' in reports[1],reports
 return saved
def preserved_tail(before,after,turns):
 assert len(after)==min(40,len(before)+2*turns)
 retained=before[-max(0,40-2*turns):] if 2*turns<40 else []
 assert after[:len(retained)]==retained
 return retained
def assert_after_goal(before,after):
 retained=preserved_tail(before[1],after[1],1)
 ids={r[0] for r in retained}
 assert [r for r in after[2] if r[0] in ids]==[r for r in before[2] if r[0] in ids]
 assert after[1][-2][1:]==("user","Wznow plan") and GOAL_EXPECTED in after[1][-1][2]
