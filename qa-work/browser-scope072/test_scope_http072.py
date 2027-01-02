"""Actual authenticated Bob loopback and exact two synthetic document reads."""
from unittest.mock import patch
import os,sys,json,hashlib,time
from pathlib import Path
from test_browser_review071_http import Test,Fixture
import ui_revision_fixture071 as F
from windows_scope072_ui import check_body,unauthorized
f=Test();f.setUp()
def trace():return [list(x) for x in f.fixture.trace]
try:
 with patch.object(Fixture,'do_GET',F.dispatch):
  f.api('review_enable',confirmation=True);a=f.open(F.URL);pin=f.pin(a)['pins'][0];time.sleep(.03);z=f.open(F.URL);assert trace()==F.EXPECTED
  d={'id':z['id'],'pin_id':pin['receipt_id'],'question':F.QUESTION,'phrase':'','before':F.BEFORE,'unit':F.UNIT,'after':F.AFTER}
  initial=f.api('review_status');session=initial['session']
  first=f.api('review_revision_prepare',**d)
  f.api('review_scope_changed072',confirmation=False,expected=400,network_ceiling071='local_only')
  f.api('review_scope_changed072',session='wrong',confirmation=True,expected=400,network_ceiling071='local_only')
  unauthorized(f,'review_scope_changed072',confirmation=True,network_ceiling071='local_only')
  assert f.api('review_status')==initial and trace()==F.EXPECTED
  # Unauthorized/invalid attempts did not revoke the existing authorized plan.
  good=f.api('review_revision_run',token=first['token'],plan_sha=first['plan_sha'],confirmation=True,network_ceiling071='local_only');check_body(good['result'])
  stale=f.api('review_revision_prepare',**d)
  lowered=f.api('review_scope_changed072',confirmation=True,network_ceiling071='local_only')
  assert lowered['session']==session and lowered['pins']==[pin] and lowered['revision_pin071']==pin['receipt_id'] and lowered['result']==good['result']
  f.api('review_revision_run',token=stale['token'],plan_sha=stale['plan_sha'],confirmation=True,network_ceiling071='local_only',expected=400)
  f.api('open',address=F.URL,network_ceiling071='local_only',expected=400)
  f.api('search',scope='web',query='Talver memory',network_ceiling071='local_only',expected=400)
  f.api('review_typed_prepare',question='Ile waży Talver?',fields=[{'label':'Masa','unit':'kg'}],network_ceiling071='local_only',expected=400)
  assert trace()==F.EXPECTED
  fresh=f.api('review_revision_prepare',network_ceiling071='local_only',**d);result=f.api('review_revision_run',token=fresh['token'],plan_sha=fresh['plan_sha'],confirmation=True,network_ceiling071='local_only');check_body(result['result']);assert result['pins']==[pin] and trace()==F.EXPECTED
  # Changing scope upward is still a new explicit review event, not an automatic execution.
  stale2=f.api('review_revision_prepare',network_ceiling071='local_only',**d);raised=f.api('review_scope_changed072',confirmation=True,network_ceiling071='legacy');assert raised['pins']==[pin] and raised['result']==result['result']
  f.api('review_revision_run',token=stale2['token'],plan_sha=stale2['plan_sha'],confirmation=True,expected=400)
  assert trace()==F.EXPECTED
  f.post('chat_send',{'text':'co potrafisz?'})
  assert not f.api('review_status')['enabled'];f.api('review_scope_changed072',session=session,confirmation=True,expected=400,network_ceiling071='local_only')
  assert trace()==F.EXPECTED
  print('PASS actual authenticated scope changes preserve exact same owner/pin/current signed evidence/result, reject wrong authority, invalidate stale plans, new local compare exact, local public open/search/typed held, new chat revokes. Exact two GET.')
  print('TRACE',json.dumps(trace()))
finally:f.tearDown()
