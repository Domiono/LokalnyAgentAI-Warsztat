# Public State pilot 070 (HOLD)

Text-only architectural prototype. Disabled by default; no UI endpoint, public effect in local registry, or production route. Synthetic fixtures only, ephemeral random test keys, no private user data. Baseline: delivered 0.69 candidate45 State/ChatAgent/Memory and reviewed recovered host-only evidence/authenticator modules.

## Actual local evidence

Actual delivered State, no model (NoModel raises), real SQLite in memory. Actual HTTP through loopback ThreadingHTTPServer and real HTTPConnection with injected DNS/transport only. Original production read_url/body/extract, strict and actual body intersection, source receipts HMAC. Source A 5kg, B7kg, wrong qualifier20kg, orphan metadata90kg and hidden unrelated criterion ignored. Cancellation after actual A capture saves signed checkpoint; serialized SQLite and State reconstruction (not OS crash or disk persistence), recover zero GET; fresh explicit selection exactly pending B, no duplicated A. In-flight reading marker interrupted on rebuild after simulated process exit exception; no automatic replay and second explicit selection limited. Actual research_stop059 cancellation in active HTTP read yields no unconfirmed source. Timeout/expiry, wrong key, tamper, stale generation/new turn, feature-off, exact one-use and expiring token, retry limit, redirect failure. Existing State.chat history remained original user row (provider never persists answer), legacy chat_clear works after explicit revoke. Capture-only response close ownership fixed for cancellation; legacy behavior unchanged.

```
test_actual_complete_and_no_model_context (__main__.Tests.test_actual_complete_and_no_model_context) ... ok
test_actual_stream_cancel_and_local_only (__main__.Tests.test_actual_stream_cancel_and_local_only) ... ok
test_approval_expires_and_new_turn (__main__.Tests.test_approval_expires_and_new_turn) ... ok
test_cancel_reconstruct_local_then_explicit_missing (__main__.Tests.test_cancel_reconstruct_local_then_explicit_missing) ... ok
test_checkpoint_tamper (__main__.Tests.test_checkpoint_tamper) ... ok
test_expired_capture_never_refetches (__main__.Tests.test_expired_capture_never_refetches) ... ok
test_failed_url_retry_bound_and_legacy (__main__.Tests.test_failed_url_retry_bound_and_legacy) ... ok
test_featureoff_and_no_approval (__main__.Tests.test_featureoff_and_no_approval) ... ok
test_restart_reading_slot_requires_explicit_retry (__main__.Tests.test_restart_reading_slot_requires_explicit_retry) ... ok
test_stale_and_wrong_key (__main__.Tests.test_stale_and_wrong_key) ... ok
----------------------------------------------------------------------
Ran 10 tests in 5.441s
OK
Actual exit 0. No response leak warnings after capture-only response.close hook. Every real HTTPResponse object .closed assertion in teardown.
```

Actual unmodified delivered candidate45 public_web.read_url('https://docs.python.org/3/library/sqlite3.html') result LIVE_BLOCKED gaierror [Errno -3] Temporary failure in name resolution. No public page read claimed. Prior live CI not proof of current provider.

## Reproduction

Materialize files into distinct private staged path recovery070/web-state-HOLD. Run PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=recovery070/web-state-HOLD:recovery070/web:recovery070/autonomy:recovery069/candidate45/bob-python python recovery070/web-state-HOLD/test_public_state_pilot070.py from project workspace root. Standalone test mutates only process-local public_web function, run isolated. Actual execution used exact concatenated hook + source + tests in one Python -c process, no filesystem writes. Packaged import test needs independent rerun.

The recovery paths are a relative test layout only. Keep the optional source hook in a dedicated isolated test process; do not apply to ordinary production files.

## Trusted host boundary

Windows host owns State, ChatAgent and UI. Feature disabled default, key must come from trusted protected host provision, active(binding) must check genuine current turn/scope/generation. Host first records actual user turn exactly and independently accepts typed public HostGoal (two exact existing DirectCompare URLs/topic and criterion literal/measure), then prepare returns ephemeral approval token and exact URL list, no network. select requires explicit_network=True from trusted UI, never prompt/model/tool output. Checkpoint persists before access, each actual source immediately signed; progress and cancellation. recover explicit local only, no GET and no automatic network replay. prepare retry with explicit event creates fresh one-use token only missing/unconfirmed URLs within max2 attempts and TTL, then explicit network selection required. Callback current checks before each read and after actual body. New ordinary turn calls before_legacy_turn on owner thread, cancel may signal any thread; current/checkpoint prevents stale results. View answer+anchor contain capture-only exact refs and status inconclusive/truth=false; full checkpoint remains host-only, no generic publication by provider. Common UI must mask public_capture070_HOLD in model context before persisting visible result, use existing browser source link display or explicit typed source cards, no extra aliases; conversation agent informed. UI-only phase completion must check current authority again. Android parity should keep separate public State checkpoint/one-use generation and known Java PublicCaptureBridge070 parser, actual readPage observer, secure AndroidKeyStore HMAC, separate stored slot states and signed receipts, local-only recover, exact missing retry, same cancel and no auto public effect. Native Android State resume not implemented here; earlier full SDK compile was for one-shot Java core.

No generic semantic planning or source truth. Host independently supplies typed criteria; literal context and numeric exact same description only. Auth cap 49152 may hold overbudget capture; no unlimited retry. HMAC integrity not rollback-resistant, protected key persistence not implemented in provider. No UI/State action wiring or native app test. No production push, public CI, user data or costs.

## Exact frozen content checksums

Source bundle SHA and individual UTF-8 bytes/SHA-256 (manifest itself excluded):

```
note_sha 597b41e05e3b0da53603c217d2dcf65c43fe41eaf5ab814a79e309ec7e927344
public_state_pilot070.py 11547 93f3f5fa03842a543ec58932791e2e33ea9350cce94444df3b77e6a6e662e896
proposed_hook_state070.py 1749 8f4ca796a7459ca36ed13b2f7dbe18d49d5748f8fa438626f2942497ae5ee454
test_public_state_pilot070.py 11360 c4ec65ca11211ddbca366bdd1c7271460a10afa1d420d84b47f7559019835e14
```
