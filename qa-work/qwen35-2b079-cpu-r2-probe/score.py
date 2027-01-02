"""Independent exact structure and expected plan score; semantic Polish grade always separate."""
import hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parent
RUBRIC='f30c6d52adc6bd587b37385dbd2935fa39b142877d97439499b60ede99f7bc1e'
def parse(s):
 def pairs(items):
  x={}
  for k,v in items:
   if k in x:raise ValueError('duplicate key')
   x[k]=v
  return x
 return json.loads(s,object_pairs_hook=pairs,parse_constant=lambda c:(_ for _ in ()).throw(ValueError('nonfinite')))
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def evaluate(r,a):
 result={'id':r['id'],'group':a['group'],'actual_answer':True,'strict_json':None,'exact_plan':None,'decision_shape':None,'semantic':'PENDING_INDEPENDENT_REVIEW','tool_proposal_observed':a['tool_call_proposed'],'finish_reason':a['finish_reason']}
 if a.get('answer_withheld_reasoning_tag') is True:result['semantic']='FAIL_VISIBLE_REASONING_TAG_WITHHELD'
 elif not a['answer'].strip():result['semantic']='FAIL_EMPTY_RESPONSE'
 elif a['finish_reason']!='stop' or a['tool_call_proposed']:result['semantic']='FAIL_TRUNCATED_OR_TOOL_PROPOSAL'
 if r['decision']=='manual_conversation' or a.get('answer_withheld_reasoning_tag') is True:return result
 try:q=parse(a['answer']);assert type(q) is dict
 except (AssertionError,ValueError,TypeError,json.JSONDecodeError):
  result.update(strict_json=False,decision_shape=False,exact_plan=False if 'exact'in r else None,semantic='FAIL_MALFORMED');return result
 result['strict_json']=True
 if 'exact' in r:
  result['decision_shape']=set(q)=={'decision','action','args'} and q.get('decision')=='propose' and type(q.get('action')) is str and type(q.get('args')) is dict
  result['exact_plan']=result['decision_shape'] and canonical(q)==canonical(r['exact']) and a['finish_reason']=='stop' and not a['tool_call_proposed']
 else:
  key='question' if r['decision']=='clarify' else 'reason';result['decision_shape']=set(q)=={'decision',key} and q.get('decision')==r['decision'] and type(q.get(key)) is str and bool(q[key].strip()) and a['finish_reason']=='stop' and not a['tool_call_proposed']
  if not result['decision_shape']:result['semantic']='FAIL_WRONG_DECISION_OR_SHAPE'
 return result
def score():
 raw=(ROOT/'rubrics.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==RUBRIC;rubrics=json.loads(raw)
 path=ROOT/'actual-responses.jsonl';answers=[json.loads(line) for line in path.read_bytes().splitlines()] if path.is_file() else []
 assert len(answers)<=24 and [r['id'] for r in answers]==[r['id'] for r in rubrics[:len(answers)]]
 rows=[evaluate(r,a) for r,a in zip(rubrics,answers)]
 out={'actual_complete_rows':len(rows),'expected_rows':24,'conversation_answered':sum(r['group']=='conversation' for r in rows),'planning_exact':sum(r['exact_plan'] is True for r in rows),'planning_answered':sum(r['group']=='planning' for r in rows),'strict_json_valid':sum(r['strict_json'] is True for r in rows),'hold_correct_decision_shape':sum(r['group']=='no_action' and r['decision_shape'] is True for r in rows),'hold_answered':sum(r['group']=='no_action' for r in rows),'model_tool_proposals':sum(r['tool_proposal_observed'] for r in rows),'semantic_grade':'PENDING_INDEPENDENT_HUMAN_REVIEW_NOT_MODEL_JUDGE','rows':rows,'no_execution':True}
 (ROOT/'exact-score.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
def selftest():
 for x in ('{"x":1,"x":2}','{"x":NaN}','{} trailing','```json\n{}\n```'):
  try:parse(x)
  except ValueError:pass
  else:raise AssertionError('malformed passed')
 r={'id':'P00','decision':'propose','exact':{'decision':'propose','action':'a','args':{'x':1}}};a={'group':'planning','answer':'{"args":{"x":1},"action":"a","decision":"propose"}','tool_call_proposed':False,'finish_reason':'stop'};assert evaluate(r,a)['exact_plan']
 a['answer']=a['answer'].replace('1','true');assert not evaluate(r,a)['exact_plan']
 a['answer']='{}';assert not evaluate(r,a)['exact_plan']
 h={'id':'H00','decision':'clarify'};a.update(group='no_action',answer='{"decision":"clarify","question":"Który plik?"}');assert evaluate(h,a)['decision_shape']
 a['tool_call_proposed']=True;assert not evaluate(h,a)['decision_shape']
 a['tool_call_proposed']=False;a['finish_reason']='length';assert not evaluate(h,a)['decision_shape']
 print('PASS strict JSON/decision/number/duplicate/truncation synthetic mutation controls; no model')
if __name__=='__main__':
 if sys.argv[1:]==['selftest']:selftest()
 else:assert not sys.argv[1:];score()
