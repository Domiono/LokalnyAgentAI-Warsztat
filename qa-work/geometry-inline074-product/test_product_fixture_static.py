"""Static assertion/order and actual parser tests; not a native UI result."""
import ast,hashlib,json,re
from pathlib import Path
p=Path(__file__).parent
src=(p/'android_inline_full074.py').read_text();tree=ast.parse(src)
fn={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
# Exercise genuine existing-host parser in isolation, no adb or app setup.
env={'re':re};exec(compile(ast.Module(body=[fn['parse_host']],type_ignores=[]),'host-parser','exec'),env)
parse=env['parse_host']
assert parse('I/BobGeometry070( 123): HOST_semantic_verified\nI/BobGeometry074(1): G074_fake\nI/BobGeometry070(1): HOST invalid text\nI/BobGeometry070(1): HOST_cleanup_done')==['HOST_semantic_verified','HOST_cleanup_done']
try:parse('I/BobGeometry070(1): HOST_cleanup_done\n'*1501)
except AssertionError:pass
else:raise AssertionError('overflow not held')
expected=['default_off_explicit_opt_in_and_empty_plan_cancel','positive_exact_saved_glb','wrong_ray_actual_native_rejection','review_draft_preserved','expired_review_no_worker','fresh_review_after_expiry_saf_cancel','project_change_invalidates_old_form','foreign_goal_not_reused','restart_retires_pending_form_no_automatic_run','history_reset_no_stale_offer_or_output']
actual=[n.value.args[0].value for n in fn['full_product'].body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='mark']
assert actual==expected
assert 'elapsed<25000' in src and 'age<20000' in src and '>=31000' in src and 'review_observed_to_click_ms_lower_bound=lower' in src
assert 'assert saved_names()==(existing or [])' in src and 'saf(cancel=True,existing=saved)' in src
assert 'original=history()' in src and 'stable(saved,[],"BobQATwo")' in src
assert 'external_files()==sorted(EXTERNAL_BASE+saved)' in src and 'EXTERNAL_BASE=external_files()' in src
assert 'checked_worker_delta(prior,False)' in src and 'assert not delta(prior)' in src
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(p/'base-map.json').read_bytes();proj=(p/'projected-map.json').read_bytes()
assert sha(raw)=='dbad313a2081eff59e418c6b794fd1e2d245d9a6e3e5256c34dd2886a68b0c23' and sha(proj)=='0080a6ae2ba7c31cf22cb0d338dae356d18ddaf37de9488f6a8d40a4ae763686'
a=json.loads(raw);b=json.loads(proj);rows=json.loads((p/'delta.json').read_bytes())
assert len(a)==5410 and len(b)==5412 and len(rows)==5
for r in rows:assert a.get(r['dest'])==r['before'] and sha((p/r['patch']).read_bytes())==r['patch_sha'] and b[r['dest']]==r['after']
assert {n for n in b if a.get(n)!=b[n]}=={r['dest'] for r in rows}
assert all(a[n]==b[n] for n in a if n.endswith(('OfflineGeometryHost070.java','GeometryReviewState070.java','UnfulfilledGoal073.java','ConversationFailure070.java')))
assert not any('GeometryDiag074' in n for n in b)
print('PASS exact five source paths, ten ordered actual future native cases, existing HOST parser and bounded timing guards; no native claim')
