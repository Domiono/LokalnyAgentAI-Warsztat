"""Actual authenticated State + fixed localhost fixture; no model, product changes or public data."""
from unittest.mock import patch
from test_browser_review071_http import Test,Fixture
import pin_fixture072 as F
import memory_browser_bridge072 as M
def trace(f):return [list(x) for x in f.fixture.trace]
f=Test();f.setUp()
try:
 with patch.object(Fixture,'do_GET',F.dispatch):
  seen=M.observe(f)
  for item in M.INITIAL:
   n=len(seen);f.post('chat_send',{'text':item[0],'network_ceiling071':'local_only'});assert len(seen)==n+1;M.verify(seen[-1],item)
  assert trace(f)==[]
  f.api('review_enable',confirmation=True);r=f.server.state.browser066;clock=[1000];r.now=lambda:clock[0]
  old=f.pin(f.open(F.A))['pins'][0];clock[0]=301000;valid=f.pin(f.open(F.B))['pins'][1];clock[0]=301001;other=f.pin(f.open(F.C))['pins'][2];clock[0]=602000;fresh=f.open(F.A)
  old_session=f.api('review_status')['session'];f.api('review_scope_changed072',confirmation=True,network_ceiling071='local_only')
  f.api('review_remove_pin072',receipt_id=old['receipt_id'],confirmation=True,network_ceiling071='local_only');new=f.pin(fresh)['pins'][2]
  assert trace(f)==F.EXPECTED
  n=len(seen);r=f.api('share',id=fresh['id'],network_ceiling071='local_only');assert len(seen)==n+1;M.verify_share(seen[-1],F.A,F.row(40));assert 'chat' in r and not f.api('review_status')['enabled']
  f.api('review_remove_pin072',session=old_session,receipt_id=new['receipt_id'],confirmation=True,expected=400,network_ceiling071='local_only')
  for item in M.AFTER_SHARE:
   n=len(seen);f.post('chat_send',{'text':item[0],'network_ceiling071':'local_only'});assert len(seen)==n+1;M.verify(seen[-1],item)
  assert trace(f)==F.EXPECTED
  f.api('review_enable',confirmation=True);s=f.api('review_status');assert s['session']!=old_session and s['pins']==[] and not s['can_pin']
  f.api('review_pin',id=fresh['id'],expected=400,network_ceiling071='local_only');assert trace(f)==F.EXPECTED
  print('PASS composed authenticated local memory/browser owner, public cached share cannot authorize private correction, exact fresh provenance and correction, old review/pins held, no extra GET.')
finally:f.tearDown()
