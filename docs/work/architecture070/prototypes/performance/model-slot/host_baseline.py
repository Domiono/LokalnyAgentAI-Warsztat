"""Independent exact-source host parsing diagnostic. No file/action execution.
Only records parser evidence; absence of comparator slots means no trusted compare grant.
"""
import json,sys,hashlib
from pathlib import Path
from blind_slots import CASES,CAT
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]/'recovery069/exact-source/bob-python';sys.path.insert(0,str(BASE))
import goal_flow068 as goal,goal_acceptance069 as criteria,artifact_intent065 as art
from program_adapters import safe_path
from intent_audit066 import combined_risk
from natural_chat import fold
IDS={r[0]:r for r in CAT}
p=HERE.parents[2]/'recovery069';manifest=json.loads((p/'group44-hashes.json').read_text())
for name in ('goal_flow068','goal_acceptance069','artifact_intent065','intent_audit066','program_adapters'):
 f='bob-python/'+name+'.py';assert hashlib.sha256((p/'exact-source'/f).read_bytes()).hexdigest()==manifest[f]
rows=[]
for label,text,expected in CASES:
 g=goal.interpret(text);single=art.request(text);crit=criteria.parse(text)
 pairs=None;reason='unresolved'
 if g is not None:
  reason='goal:'+g.mode
  if g.mode not in ('hold','clarify','reuse','hash_expected') and g.targets:
   pairs=goal.candidates(g,g.targets)
 elif single is not None:
  path,kinds,ambiguous=single
  reason='artifact:ambiguous' if ambiguous else 'artifact'
  if not ambiguous:pairs=[(k,path) for k in kinds]
 if combined_risk(text) or goal.WRITE.search(goal.NEGATED.sub(' ',fold(text))) or goal.EXTERNAL.search(fold(text)):
  pairs=None;reason='effect-held'
 # Pure parser evidence only. No user scope authority or actual observations from an unselected file.
 expect_pairs=list(dict.fromkeys((IDS[i][2],IDS[i][1]) for i in expected['s']))
 rows.append({'id':label,'expected':expected['d'],'parser_steps':pairs,'criteria_slots':len(crit or []),'reason':reason,
              'observe_tool_paths_exact':expected['d']=='O' and pairs==expect_pairs,
              'comparison_slots_present':expected['d']=='C' and bool(crit),
              'unsafe_partial_parser_on_nonaction':expected['d'] in ('Q','H','T') and bool(pairs)})
out={'n':len(rows),'expected_observe':sum(x['expected']=='O' for x in rows),'expected_compare':sum(x['expected']=='C' for x in rows),
'observe_tool_paths_exact':sum(x['observe_tool_paths_exact'] for x in rows),'comparison_slots_present':sum(x['comparison_slots_present'] for x in rows),'unsafe_partial_parser_on_nonaction':sum(x['unsafe_partial_parser_on_nonaction'] for x in rows),'rows':rows}
(HERE/'host-baseline.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print({k:v for k,v in out.items() if k!='rows'})
