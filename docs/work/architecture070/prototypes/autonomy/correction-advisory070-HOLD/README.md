# Inferred cancellation advisory + one-use host control — 0.70 HOLD
Separate synthetic local research prototype, no release source changes, no native Bob UI integration. Continues typed correction-contract070-HOLD. No external weights, private data, paid services or arbitrary execution.

## Measured advisory, NOT authority
Tiny local CPU TF-IDF word/character feature union + logistic regression on 48 labelled synthetic training phrases. Actual learned inference on frozen disjoint 24 Polish holdout phrases (no exact train overlap): 18/24 correct raw role, 10/10 cancellation recall, **4 false-cancel negatives** including quoted instruction, negated export and mixed delete. Fit ~0.052s, all 24 inference ~0.046s on current host. No promotion as safe language/semantic classifier, confidence does not grant anything. Only 2 cases selected high-confidence cancel prompt wording by the chosen score+margin advisory threshold. This is not a calibrated model safety threshold; all inferred natural moves still require an explicit host choice. No model weights serialized; source + locked synthetic data + actual result only.

## Host choice bridge
- User natural text ingress is authenticated and assigned a new epoch **before** asynchronous advisory inference. Slow/late advisory completion cannot create a stale prompt: matching current signed ingress ID/hash/epoch, current exact goal incarnation/ticket, pending proposal ID and verified comparison receipt hash required. A newly arrived user event invalidates previous choice. Actual delayed callback test verifies this race.
- Sparse model suggests role and confidence only. Host constructs one brief cancel-only or neutral clarification with fixed choices "Anuluj zapis i pokaż różnice" and "Nie zmieniaj zadania." No model-supplied path, effect, consent, action button, output or writer. False-cancel recommendations cannot change the active task without explicit host user selection. Unknown/mixed requests can be handled by separate future consent-aware flows, never auto executed by this reducer.
- An explicit host cancel control (current ticket, actual control event) directly invokes typed capability reduction, bypassing classifier and extra confirmation. The existing typed correction contract can also accept a separately independently verified user intent; this prototype does not claim natural semantic binder can do so. Natural uncertainty yields one choice only, no duplicate prompt after selection.
- Signed host challenge includes current ingress SHA/ID/epoch, exact current goal ticket, pending proposal ID, receipt digest, random challenge ID, status and expiry. Choice consumed only through verified host UI/CLI control channel; not an agent/model tool. Within one SQLite BEGIN IMMEDIATE transaction, verify challenge and active state, consume choice and perform active-goal authenticated CAS reduction (or keep unchanged). No stale/old/replay/wrong/expired/forged choice can authorize reduction. New ingress/cancel invalidates prior open or awaiting challenge. Existing correction checks actual two source SHAs before showing retained historical verified comparison; source drift holds old result. No TXT write capability, proposal only.
- Hosts must preserve active goal ingress epoch and single-worker/transaction lifecycle, verify UI publication after callback ticket, use protected separate per-install HMAC domains/keys, and never expose signer/choice control API as a model tool. Current real app UI/native integration and strong key provider remain HOLD. Signed state is not anti-rollback or defense to compromised key/process. No effectful export dispatch included.

## Actual tests
test_bridge070.py 7/7 PASS, including:
1. Actual tiny ranker all 24 locked messages; all raw false-cancel negatives leave existing activity exactly unchanged; explicit keep consumes challenge only, no output/write.
2. Actual natural phrase ranks then one host choice cancels, shows verified comparison, no second confirmation; replay held.
3. Explicit cancel control directly cancels and invalidates previous open choice.
4. New ingress invalidates stale challenge, mixed unauthorized escalation control rejected, keep/current and replay validated.
5. Expired and forged signed challenge held.
6. Actual separate worker delayed ranker callback after newer authenticated ingress → superseded (no stale prompt). Only latest challenge accepted.
7. Actual CLI process printed in-chat-style question with two choices; explicit choice consumed to verified diff, no second question, actual separate process restart rejects stale choice. This is real CLI harness, NOT Android/Windows app UI proof.
All file-source fixtures byte-identical after tests; no output created, no write authority. Underlying actual two-file comparison and typed correction used, not fake generated result.

## Reproduce
From this directory:
    export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    base=<recovered-exact-source>/bob-python
    autonomy=<autonomy>
    export PYTHONPATH="$autonomy:$autonomy/correction-contract070-HOLD:$base:$base/tests"
    python advisory070.py
    python test_bridge070.py

TfidfVectorizer and LogisticRegression via installed scikit-learn 1.8.0. No new dependency added to product. Real native-compatible Java challenge/ingress adapter is separate next milestone. No production edits or release build.
