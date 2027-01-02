"""Actual stream parser/phase checks on synthetic lines; no native execution claim."""
from pathlib import Path
import ast,json,hashlib
from host_stream074 import Capture,check_phase
p=Path(__file__).parent
def line(t,tag,msg):return f'{t:.3f}  1234  2345 I {tag}: {msg}\n'.encode()
cap=Capture();token='012345abcdef'
def mark(i,t):cap.feed(line(t,'BobGeometryQA074',f'Q074_{token}_{i:04d}'));return cap.records[-1]
def host(t,msg):cap.feed(line(t,'BobGeometry070',msg))
a=mark(1,1.0)
for i,n in enumerate(['HOST_page_origin_ok','HOST_BOBGEOM070_worker_constructed','HOST_receipt_hash_verified','HOST_semantic_verified','HOST_cleanup_done']*2):host(1.05+i*.02,n)
b=mark(2,2.0);assert check_phase(cap.records,a,b,2,0)['receipt_count']==2
# No reliance on re-reading a retained prefix: append new phases to continuously captured sequence.
c=mark(3,3.0);d=mark(4,34.0);assert not check_phase(cap.records,c,d,0,0)['host_seqs']
e=mark(5,35.0)
for i,n in enumerate(['HOST_page_origin_ok','HOST_BOBGEOM070_worker_constructed','HOST_receipt_hash_verified','HOST_semantic_verified','HOST_cleanup_done']*2):host(35.05+i*.02,n)
f=mark(6,36.0);assert check_phase(cap.records,e,f,2,0)['receipt_count']==2
assert len(cap.records)==26 and not cap.snapshot()['fatal_exception']
for args in ((cap.records,a,b,1,0),(cap.records,a,b,0,0)):
 try:check_phase(*args)
 except AssertionError:pass
 else:raise AssertionError('wrong worker count accepted')
bad=[dict(r)for r in cap.records];bad[1]['epoch']='0.100'
try:check_phase(bad,a,b,2,0)
except AssertionError:pass
else:raise AssertionError('timestamp outside action accepted')
try:cap.feed(b'bad BobGeometry070 : HOST_cleanup_done\n')
except AssertionError:pass
else:raise AssertionError('unparsed scoped record silently ignored')
small=Capture();small.MAX_BYTES=5
try:small.feed(b'123456')
except AssertionError:pass
else:raise AssertionError('overflow accepted')
src=(p/'android_inline_remainder074.py').read_text();f=next(x for x in ast.parse(src).body if isinstance(x,ast.FunctionDef)and x.name=='remainder')
names=[n.value.args[0].value for n in f.body if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=='mark']
assert names==['setup_positive_exact_saved_glb','expired_review_no_worker','fresh_review_after_expiry_saf_cancel','project_change_invalidates_old_form','foreign_goal_not_reused','restart_retires_pending_form_no_automatic_run','history_reset_no_stale_offer_or_output']
assert 'saf(cancel=True,existing=saved)'in src and '>=31000'in src and 'elapsed<25000'in src and 'age<20000'in src
assert 'external_files()==sorted(EXTERNAL_BASE+saved)'in src and 'stream.finish()'in src
print('PASS bounded actual-format parser and action count/timestamp mutation tests, seven ordered future targeted native cases; no native claim')
