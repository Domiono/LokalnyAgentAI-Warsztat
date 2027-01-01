"""Actual authenticated loopback with fresh/expired captures. No public traffic."""
from test_browser_review071_http import Test,A,B,C
import json
f=Test();f.setUp()
try:
 f.api('review_enable',confirmation=True);r=f.server.state.browser066;clock=[1000];r.now=lambda:clock[0]
 a=f.open(A);old=f.pin(a)['pins'][0];clock[0]=301000;b=f.open(B);valid=f.pin(b)['pins'][1];c=f.open(C);other=f.pin(c)['pins'][2]
 clock[0]=602000;fresh=f.open(A);status=f.api('review_status');assert status['pins']==[old,valid,other] and status['pin_status072']=={old['receipt_id']:False,valid['receipt_id']:True,other['receipt_id']:True} and not status['can_pin']
 q=dict(question='Porównaj masę Noro.',phrase='Masa Noro wynosi',before='',unit='',after='',network_ceiling071='local_only')
 ids=[valid['receipt_id'],other['receipt_id']]
 f.api('review_compare',ids=[old['receipt_id'],valid['receipt_id']],expected=400,**q)
 plan=f.api('review_compare',ids=ids,**q)
 for inputs in ({'receipt_id':old['receipt_id'],'confirmation':False},{'receipt_id':'0'*64,'confirmation':True},{'receipt_id':old['receipt_id'],'confirmation':True,'session':'wrong'}):
  f.api('review_remove_pin072',expected=400,network_ceiling071='local_only',**inputs)
 assert f.api('review_status')==status
 result=f.api('review_compare_run',token=plan['token'],plan_sha=plan['plan_sha'],confirmation=True,network_ceiling071='local_only')['result']
 assert result['network_attempted'] is False
 next_plan=f.api('review_compare',ids=ids,**q)
 frozen=f.api('review_status')
 after=f.api('review_remove_pin072',receipt_id=old['receipt_id'],confirmation=True,network_ceiling071='local_only')
 assert after['session']==status['session'] and after['pins']==[valid,other] and after['pin_status072']=={i:True for i in ids} and after['can_pin'] and after['result']==result
 f.api('review_compare_run',expected=400,token=next_plan['token'],plan_sha=next_plan['plan_sha'],confirmation=True,network_ceiling071='local_only')
 f.api('review_remove_pin072',receipt_id=old['receipt_id'],confirmation=True,expected=400,network_ceiling071='local_only')
 # Fresh actual A already observed. No GET to pin or compare it, and no new capture authority.
 f.pin(fresh);after=f.api('review_status');new=after['pins'][2]
 assert new['url']==old['url'] and new['receipt_id']!=old['receipt_id'] and new['captured_ms']>old['captured_ms'] and all(after['pin_status072'].values()) and not after['can_pin']
 f.api('review_remove_pin072',receipt_id=old['receipt_id'],confirmation=True,expected=400,network_ceiling071='local_only');assert f.api('review_status')==after
 p=f.api('review_compare',ids=[new['receipt_id'],other['receipt_id']],**q)
 done=f.api('review_compare_run',token=p['token'],plan_sha=p['plan_sha'],confirmation=True,network_ceiling071='local_only')['result']
 assert done['network_attempted'] is False and done['truth_verified'] is False and [i['url'] for i in done['sources']]==[A,C]
 assert f.fixture.trace==[('docs.example.org','/manual/guide.html'),('docs.example.org','/manual/reference.html'),('other.example.org','/guide.html'),('docs.example.org','/manual/guide.html')]
 print('PASS actual authenticated HTTP expired nonselectable, exact current-owner unpin only, wrong/missing/old held, pending preserved on rejects then invalidated on valid removal, still valid pins/result preserved, fresh capture reused, total four GET, no auto read.')
 print('TRACE',json.dumps(f.fixture.trace))
finally:f.tearDown()
