# Rebuilt 0.70 HOLD autonomy prototype after workspace reset
Prior isolated Python/Java packages were lost when cloud workspace reset. All code in this directory newly reconstructed from prior design, not identical restoration. New actual tests below against recovered exact group44 source in recovery069/exact-source. No group44/group45 production edits or release/CI push. No new costs/model inference/private data.

## Rebuilt Python core and host adapters
auth070.py: host-only ephemeral 32-byte HMAC-SHA256 full checkpoint envelope, duplicate-key/nonfinite/oversize/wrong key/unsigned/forged tag denied. Exact domain BobAI/dependency-checkpoint070/1 followed by NUL, existing canonical goal contract. Public SHA is identity check, never authenticity. No key in model, catalogue, checkpoint or repo. Host key test only; Android KeyStore/Windows DPAPI runtime not implemented. Auth protects against DB corruption/unauthorized DB writer without host key; no confidentiality, anti-rollback or defense to compromised process/host key. All writes/remote/public effects denied by executor.
controller070.py: registry metadata/closed bounded argument schema + exact independent trusted expected plan, existing GoalContract068, typed effect/network, topology/dependency, provider verification and receipt policy; no model-supplied path/shell/approval. SQLite CAS HMAC checkpoint; each verified receipt preserved; independent branch continues, failed dependency blocked zero attempts; bounded exact-read retry only transient source mutation; cancel/cooperative deadline/resume. Historical source proof is explicitly historical, current-snapshot provider may revalidate actual data. Unknown effect/target/dependency never dispatch.
providers070.py: existing recovered PNG/WAV/CSV parser actual bytes + existing goal_flow host parser and goal_acceptance evaluator. Explicit two typed user goals; no invented semantic model authority. Independent report recomputation from bounded 4 MiB source snapshot, before/after source hash; exact source/project scope; only actual supported operations. Safe path checks, no SAF implementation. Fresh synthetic files and actual report criteria. 4/4 test_python070.py PASS, including actual complete/false criterion, invalid WAV + blocked dependent, retry limit, root-like public rehash attack held, actual historical receipt resume after source mutation, forged path/effect/cycle no dispatch.

## Rebuilt Java controller actual JVM parity
Portable070.java: strict bounded duplicate-key rejecting portable integer JSON, Unicode codepoint canonical sorting, HMAC envelope interoperable with Python; integer-only fail closed on other JSON numeric forms. Test uses software SecretKeySpec with ephemeral 32B host key only, not Android Keystore.
Runner070.java: actual authenticated read-only typed dependency controller, authorized host plan, per-step CAS file checkpoint test store with lock+atomic rename+fsync, retry/cancel/resume, full payload/step identity. File store is JVM fixture only, production should use SQLite CAS.
TestRunner070.java: actual recovered group44 pure Java parsers PngInfo052, WavCheck055, CsvCheck053 compiled without modification; direct verified fresh file snapshots and independent recompute; historical criterion exact result. Real Python host binder provides fixture catalog and exact approved plan; not model-supplied data or arbitrary tool authority.
parity_java070.py 8 actual scenarios PASS comparing whole receipts, not just status counts:
- valid actual three media/data read and three dependent criteria 6/6 incl false PNG requirement;
- invalid WAV 4/6, dependent blocked zero attempts; exact retry once 6/6; repeated mutation max2 then blocks dependent;
- actual cancel, controlled cooperative deadline, actual JVM process halt73 after durable dependent start; separate JVM restart and Python independent SQLite reopen of actual same Java HMAC checkpoint with same ephemeral key, complete identical receipts, verified historical source changed but earlier proof retained, no duplicate completed dispatch;
- during cancel actual root attack 8000→9000 frequency/public rehash and old MAC held before any event/dispatch; original altered envelope retained, test restores authentic raw for legitimate resume. Invented source before checkpoint/dispatch rejected.
Actual command java -m jdk.compiler/com.sun.tools.javac.Main -source 8 -target 8 compilation with OpenJDK21; no recovered Android SDK/ADB/ART test after machine loss. Do not claim prior lost SDK/D8 output as current artifact proof.

## Live user correction acceptance
live_goal070.py + test_live070.py 2/2 new actual PASS. Synthetic exact two TXT file read and existing textdiff verified comparison, explicit staged export proposal (not actual writer). Separate worker thread waits with old ticket. User correction "Jednak nic nie zapisuj, pokaż tylko różnice w rozmowie." explicitly recognized and host_intent chat_only: authenticated CAS rotates incarnation/generation/goal/plan, cancels and revokes pending proposal; current exact source SHAs rechecked. If unchanged, preserved earlier verified report displayed in conversation; if changed, honest needs-fresh, no old diff shown as actual current. Old async preview completion rejected and actual separate process restart with same protected ephemeral test key still rejects stale capability. Existing proposal-ready revocation also tested. No TXT output ever created, authorize_write always false, originals preserved. This is prototype explicit correction binding and synthetic proposal verifier, not full natural chat mid-run integration or effectful dispatch. Production must bind incarnation check within same CAS transaction/UI publication, and actual effects need separate authority/atomic receipts.

## Reproduce
From this directory:
    base=$PWD/recovery069/exact-source/bob-python
    androidsrc=$PWD/recovery069/exact-source/bob-android/src/pl/localagent/ai
    export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$base:$base/tests"
    python test_python070.py
    python test_live070.py
    mkdir -p classes
    java -m jdk.compiler/com.sun.tools.javac.Main -source 8 -target 8 -encoding UTF-8 -d classes java/pl/localagent/ai/{Portable070,Runner070,TestRunner070}.java "$androidsrc"/{PngInfo052,WavCheck055,CsvCheck053}.java
    python parity_java070.py
No actual secrets persisted in artifacts; temporary synthetic host keys outside source/project/db. Confirmed no writes to project except deliberate fixture mutation. This branch remains HOLD. 
