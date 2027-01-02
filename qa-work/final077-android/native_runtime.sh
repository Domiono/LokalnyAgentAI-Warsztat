#!/usr/bin/env bash
set -euo pipefail
# Exact static matrix tuple; environment values never evaluated as shell.
case "${BOB_MATRIX_ID:?}|${BOB_CASES:?}|${BOB_INJECTS:?}|${BOB_RUNTIME:?}" in
  'local-goals|goal_flow068 goal_repair_follow068 wav_trim_follow068 goal_report068|none|goal') ;;
  'legacy-local-read|legacy_read_compat069|none|none') ;;
  'local-creative|presetlocal066 modelmaterial067 scenegoal068 radialgoal068 local_chair_save068 parametricrevision069 glbfitdims069|none|creative') ;;
  'local-programming|task_status067 copytests067 codinggoal068 javagraph069 godotstart069|none|coding') ;;
  'legacy-web|web_capability066|inject_webcapability066.py|none') ;;
  'legacy-workshop|workshop_generator066|inject_workshop_generator066.py|none') ;;
  'public-research|goal_public068|inject_goal_public068.py|none') ;;
  'research-report|research_report068|inject_research_report068.py|none') ;;
  'local-memory069|file_choice_memory069 branch_transfer069 goal_selective_recheck069|none|memory') ;;
  'web-recovery069|research_recovery_body069|inject_research_recovery_body069.py|none') ;;
  'review-revision069|reviewrevision069|none|none') ;;
  'web-twoquestions069|research_twoquestions069|inject_research_twoquestions069.py|none') ;;
  'native-apps069|app_intent069 native_compose_intent069|none|apps') ;;
  'browser-scope072|browser_scope072|none|none') ;;
  'browser-pin-memory072|browser_pin072|none|none') ;;
  'own-name072|own_name072|none|none') ;;
  'context072|required_context072|inject_required_context072.py|none') ;;
  'model-import072|model_import072|none|none') ;;
  'model-setup072|model_setup072|none|none') ;;
  'combined-continuity073|combined073|none|none') ;;
  'web-dialog073|dialog073|none|none') ;;
  'certainty074|certainty074|none|none') ;;
  'owner074|owner074|none|none') ;;
  'details074|details074|none|none') ;;
  'model-label074|model-label074|none|none') ;;
  'model-stop074|model-stop074|none|none') ;;
  'health074|health074|none|none') ;;
  'arithmetic074|arithmetic074|none|none') ;;
  'aspect074|aspect074|none|none') ;;
  'context-handoff075|context-handoff075|none|none') ;;
  'unmet-choice075|unmet-choice075|none|none') ;;
  'dated-table075|dated-table075|none|none') ;;
  'spatialworkshop075|spatialworkshop075|none|none') ;;
  'research-combined076|research-combined076|none|none') ;;
  'table-identity076|table-identity076|none|none') ;;
  'sample077-document|sample077-document|none|none') ;;
  'sample077-collection|sample077-collection|none|none') ;;
  'sample077-numeric|sample077-numeric|none|none') ;;
  'lateral077|lateral077|none|none') ;;
  'independent-anchor078|independent-anchor078|none|none') ;;
  'claim-copy078|claim-copy078|none|none') ;;
  *) printf 'HOLD unexpected exact QA matrix tuple\n' >&2; exit 1 ;;
esac
mkdir -p result
cp /tmp/bob-build.log result/
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
adb_exact="$(realpath -e -- "$ANDROID_HOME")/platform-tools/adb"
test -f "$adb_exact" && test -x "$adb_exact" && test ! -L "$adb_exact"
test "$(realpath -e -- "$adb_exact")" = "$adb_exact" && test "$(command -v adb)" = "$adb_exact"
export JAVA_HOME="$JAVA_HOME_21_X64";export PATH="$JAVA_HOME/bin:$PATH"
export ANDROID_USER_HOME="$RUNNER_TEMP/bob-android-user"
export ANDROID_AVD_HOME="$RUNNER_TEMP/bob-android-avd"
test ! -e "$ANDROID_USER_HOME" && test ! -L "$ANDROID_USER_HOME" && test ! -e "$ANDROID_AVD_HOME" && test ! -L "$ANDROID_AVD_HOME"
mkdir -p "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
echo 'no' | avdmanager create avd --force -n bobqa -p "$ANDROID_AVD_HOME/bobqa.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
find "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME" -maxdepth 2 -name '*.ini' -print
test -f "$ANDROID_AVD_HOME/bobqa.ini"
emulator -list-avds | grep -Fx bobqa
  serial=emulator-5554
  export ANDROID_SERIAL="$serial"
  devices="$(timeout 20 adb devices)"
  test -z "$(printf '%s\n' "$devices" | awk 'NR>1 && NF{print $1}')"
  setsid emulator -avd bobqa -port 5554 -memory 4096 -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none > /tmp/emulator.log 2>&1 &
  ep=$!
  owned=0
  source qa-work/unfulfilled-combined073/scoped_cleanup.sh
  finish_combined() {
    local rc=$?
    set +e
    if [ -d group-output ]; then if [ -d result ]; then mv result group-output/interrupted || rc=1; fi; mv group-output result || rc=1; fi
    mkdir -p result || rc=1
    (exit "$rc")
    cleanup_guest
  }
  trap finish_combined EXIT
  for i in $(seq 1 40); do
    pg="$(ps -o pgid= -p "$ep" | tr -d ' ')" || pg=''
    if [ "$pg" = "$ep" ]; then owned=1; break; fi
    sleep .1
  done
  test "$owned" = 1
timeout 150 adb wait-for-device || { tail -100 /tmp/emulator.log; exit 1; }
for i in $(seq 1 90); do if [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; then break; fi; sleep 4; done
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1
  test "$(adb get-serialno | tr -d '\r')" = "$serial"
  guest_identity
  test "$(adb -s "$serial" shell getprop ro.build.version.sdk | tr -d '\r')" = 35
  test "$(adb -s "$serial" shell getprop ro.product.cpu.abi | tr -d '\r')" = x86_64
  devices="$(timeout 20 adb devices)"
  test "$(printf '%s\n' "$devices" | awk 'NR>1 && NF{print $1}')" = "$serial"
adb shell input keyevent 82
sleep 12
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0
if adb -s "$serial" shell pm path pl.localagent.ai.bob | grep -q "^package:"; then echo "HOLD preexisting app"; exit 1; fi
adb install /tmp/QA-ONLY.apk
export BOB_DISPOSABLE_HISTORY=1
if [[ "${BOB_MATRIX_ID}" = legacy-web ]]; then export BOB_WEB_CAPABILITY_FIXTURE=1; fi
# This VM has only disposable QA data; never clear a physical device.
adb get-serialno | grep -q '^emulator-'
mv result group-output
test_failed=0
mkdir -p group-output/native-runtime
runtime_test() {
  local name="$1"; shift
  set +e
  BOB_TEST_ONLY=1 bash "$@" 2>&1 | tee "group-output/native-runtime/$name.txt"
  local rc=${PIPESTATUS[0]}
  set -e
  echo "$name runtime=$rc" | tee -a group-output/status.txt
  if [ "$rc" != "0" ]; then test_failed=1; fi
}
case "$BOB_RUNTIME" in
  goal)
    runtime_test parser_init068 qa-work/run_parser_init068.sh /tmp/QA-ONLY.apk
    runtime_test goal_runner068 qa-work/run_goal_runner068.sh
    runtime_test artifact_receipt068 qa-work/run_artifact_receipt068.sh
    ;;
  creative)
    runtime_test creativechoice_init066 qa-work/run_creativechoice_init066.sh
    ;;
  coding)
    runtime_test repair_transfer067 qa-work/run_repairtransfer067.sh
    ;;
  memory)
    runtime_test goal_selective_recheck069 qa-work/run_goal_selective_recheck069.sh /tmp/QA-ONLY.apk
    ;;
  apps)
    runtime_test app_intent069 qa-work/run_app_intent069.sh /tmp/QA-ONLY.apk
    runtime_test native_compose_intent069 qa-work/run_native_compose_intent069.sh /tmp/QA-ONLY.apk
    ;;
  none) ;;
  *) exit 2 ;;
esac
if [[ "${BOB_MATRIX_ID}" = research-combined076 ]]; then
  guest_identity
  test "$(adb -s "$serial" get-serialno | tr -d '\r')" = "$serial"
  remote=/data/local/tmp/bob-research-combined076-owned
  set +e; adb -s "$serial" shell test -e "$remote"; remote_rc=$?; set -e
  test "$remote_rc" = 1
  adb -s "$serial" shell mkdir "$remote"
  adb -s "$serial" push /tmp/QA-ONLY.apk "$remote/probe.apk"
  adb -s "$serial" shell chmod 444 "$remote/probe.apk"
  set +e
  art_ok=0
  for cls in ResearchChecks059 ResearchAudit059 ResearchStop059; do
    timeout --kill-after=10s 180s adb -s "$serial" shell "CLASSPATH=$remote/probe.apk app_process /system/bin pl.localagent.ai.Test$cls" | tee "group-output/native-runtime/legacy-$cls.txt"
    test "${PIPESTATUS[0]}" = 0 && grep -q '^PASS:' "group-output/native-runtime/legacy-$cls.txt" || art_ok=1
  done
  adb -s "$serial" shell rm "$remote/probe.apk" || art_ok=1
  adb -s "$serial" shell rmdir "$remote" || art_ok=1
  adb -s "$serial" shell test -e "$remote"; remote_rc=$?
  set -e
  test "$remote_rc" = 1 && test "$art_ok" = 0
  printf 'PASS exact own guest test APK copy absent; three legacy ART tests\n' > group-output/native-runtime/legacy-art-cleanup.txt
  echo 'research-combined076-art runtime=0' | tee -a group-output/status.txt
fi
for name in $BOB_CASES; do
  adb shell cmd statusbar collapse || true
  adb shell am force-stop pl.localagent.ai.bob
  adb shell pm clear pl.localagent.ai.bob | grep -q Success
  adb shell rm -rf /sdcard/Documents/BobQA
  adb logcat -c
  mkdir -p result
  set +e
  if [[ "$name" = required_context072 ]]; then export PYTHONPATH="$PWD/bob-python:$PWD/qa-work"; fi
  if [[ "$name" = combined073 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work"
    timeout 1200 python3 qa-work/unfulfilled-combined073/android_combined073.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = dialog073 ]]; then
    export PYTHONPATH="$PWD/qa-work:$PWD/qa-work/dialog073"
    python3 qa-work/dialog073/android_dialog073.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = certainty074 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/certainty074"
    timeout 1800 python3 qa-work/certainty074/android074.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = owner074 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/owner074"
    timeout 1800 python3 qa-work/owner074/android074.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = details074 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/details074"
    timeout 1800 python3 qa-work/details074/android074.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = model-label074 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/model-selection074"
    timeout 1800 python3 qa-work/model-selection074/android_import072.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = model-stop074 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/explicit-model-stop074"
    timeout 1800 python3 qa-work/explicit-model-stop074/android_stop074.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = health074 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/pending-health-android074"
    timeout 1800 python3 qa-work/pending-health-android074/android_pending_health074.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = arithmetic074 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/arithmetic074"
    timeout 1800 python3 qa-work/arithmetic074/android074.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = aspect074 ]]; then
    export BOB_ASPECT074_REVIEWED_NATIVE_GATE=1 PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/photo-square-aspect074"
    test ! -e "$RUNNER_TEMP/aspect074-square.png" && test ! -L "$RUNNER_TEMP/aspect074-square.png" || exit 1
    python3 - "$RUNNER_TEMP/aspect074-square.png" <<'PYSQUARE'
import sys
from common074 import CASES,make
make(next(c for c in CASES if c['name']=='square-disk'),sys.argv[1])
PYSQUARE
    bash qa-work/photo-square-aspect074/run_art_square074.sh /tmp/QA-ONLY.apk "$RUNNER_TEMP/aspect074-square.png" "$PWD/result" || exit 1
    timeout 3000 python3 qa-work/photo-square-aspect074/android_aspect074.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
    rm -f -- "$RUNNER_TEMP/aspect074-square.png"
  elif [[ "$name" = context-handoff075 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/context-handoff075"
    timeout 1800 python3 qa-work/context-handoff075/android075.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = unmet-choice075 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/unmet-choice075"
    timeout 1800 python3 qa-work/unmet-choice075/android075.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = dated-table075 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/dated-table075"
    timeout 1800 python3 qa-work/dated-table075/android075.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = spatialworkshop075 ]]; then
    bash qa-work/spatial-workshop075-final/run_case075.sh 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = research-combined076 ]]; then
    export PYTHONPATH="$PWD/qa-work:$PWD/qa-work/research-combined076"
    timeout 3000 python3 qa-work/research-combined076/android076.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = table-identity076 ]]; then
    export PYTHONPATH="$PWD/qa-work:$PWD/qa-work/table-identity076"
    timeout 3000 python3 qa-work/table-identity076/android076.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = sample077-document || "$name" = sample077-collection || "$name" = sample077-numeric ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/example077"
    timeout 2400 python3 qa-work/example077/android_example077.py "${name#sample077-}" 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = lateral077 ]]; then
    export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/lateral_spatial077"
    guest_identity
    adb -s "$serial" shell cmd connectivity airplane-mode enable
    adb -s "$serial" shell svc wifi disable
    adb -s "$serial" shell svc data disable
    test "$(adb -s "$serial" shell settings get global airplane_mode_on | tr -d '\r')" = 1 || exit 1
    test "$(adb -s "$serial" shell settings get global wifi_on | tr -d '\r')" = 0 || exit 1
    timeout 1100 python3 qa-work/lateral_spatial077/native_ui.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = independent-anchor078 ]]; then
    export PYTHONPATH="$PWD/qa-work:$PWD/qa-work/anchor077"
    guest_identity
    timeout 2400 python3 -B qa-work/anchor077/android077.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  elif [[ "$name" = claim-copy078 ]]; then
    export PYTHONPATH="$PWD/qa-work:$PWD/qa-work/claim-copy078"
    guest_identity
    timeout 2400 python3 -B qa-work/claim-copy078/android078.py 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  else
    python3 "qa-work/android_${name}.py" 2>&1 | tee result/ui.txt
    rc=${PIPESTATUS[0]}
  fi
  if [[ "$name" = combined073 && "$rc" = 0 ]]; then
    grep -q '^PASS actual combined Android unmet continuity, explicit DOXC and ordinary one-retry/second-length hold; synthetic transport only' result/ui.txt || rc=1
    for f in combined-local.txt combined-response-direct.txt combined-response-retry.txt combined-response-limit.txt combined-http-direct.txt combined-http-retry.txt combined-http-limit.txt; do
      test -f "result/native-runtime/$f" && cp "result/native-runtime/$f" group-output/native-runtime/ || rc=1
    done
    adb logcat -d -b crash > result/crash.log || rc=1
    test ! -s result/crash.log || rc=1
    adb uninstall pl.localagent.ai.bob || rc=1
  elif [[ "$name" = dialog073 && "$rc" = 0 ]]; then
    grep -q '^PASS actual Android UI closed-dialog exact visible source citations, ordinary links/table, local-only zero and signed owner reset and exact local followups; 14 synthetic GET only.' result/ui.txt || rc=1
    for f in dialog073-evidence.txt dialog073-trace.txt; do
      test -f "result/$f" && cp "result/$f" group-output/native-runtime/ || rc=1
    done
  fi
  if [[ "$rc" = 0 ]]; then
    case "$name" in
      certainty074)
        grep -q '^PASS actual Android UI certainty source continuity five exact bindings' result/ui.txt || rc=1
        for f in certainty074-evidence.txt certainty074-trace.txt; do test -f "result/$f" && cp "result/$f" group-output/native-runtime/ || rc=1; done
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      owner074)
        grep -q '^PASS actual Android UI immediate owner continuity, 14 turns, 5 exact synthetic GET' result/ui.txt || rc=1
        for f in owner074-evidence.txt owner074-trace.txt; do test -f "result/$f" && cp "result/$f" group-output/native-runtime/ || rc=1; done
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      details074)
        grep -q '^PASS actual Android UI closed details signed direct eight sources, 10 synthetic GET' result/ui.txt || rc=1
        for f in details074-evidence.txt details074-trace.txt; do test -f "result/$f" && cp "result/$f" group-output/native-runtime/ || rc=1; done
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      model-label074)
        grep -q '^PASS actual Android selection label overlap rollback' result/ui.txt || rc=1
        control="$RUNNER_TEMP/final074-model-label074-proof";safe="$RUNNER_TEMP/final074-model-label074-safe"
        test ! -e "$control" && test ! -L "$control" && test ! -e "$safe" && test ! -L "$safe" || exit 1
        mkdir -p "$control/gated";cp -a result/. "$control/gated/"
        python3 qa-work/model-selection074/verify_selection074.py "$control" | tee group-output/native-runtime/model-label074-verified.txt || rc=1
        test "${PIPESTATUS[0]}" = 0 || rc=1
        python3 qa-work/model-selection074/sanitize_proof.py "$control" "$safe" || rc=1
        if [ -d "$safe/gated" ]; then for f in "$safe/gated/"*; do test -f "$f" && cp "$f" "group-output/native-runtime/model-label074-$(basename "$f").txt"; done; else rc=1; fi
        rm -rf -- "$control" "$safe";test ! -e "$control" && test ! -e "$safe" || rc=1
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      model-stop074)
        grep -q '^PASS actual Android explicit stop and fresh reclaim' result/ui.txt || rc=1
        control="$RUNNER_TEMP/final074-model-stop074-proof";safe="$RUNNER_TEMP/final074-model-stop074-safe"
        test ! -e "$control" && test ! -L "$control" && test ! -e "$safe" && test ! -L "$safe" || exit 1
        mkdir -p "$control/gated";cp -a result/. "$control/gated/"
        python3 qa-work/explicit-model-stop074/verify_stop074.py "$control" | tee group-output/native-runtime/model-stop074-verified.txt || rc=1
        test "${PIPESTATUS[0]}" = 0 || rc=1
        python3 qa-work/explicit-model-stop074/sanitize_proof.py "$control" "$safe" || rc=1
        if [ -d "$safe/gated" ]; then for f in "$safe/gated/"*; do test -f "$f" && cp "$f" "group-output/native-runtime/model-stop074-$(basename "$f").txt"; done; else rc=1; fi
        rm -rf -- "$control" "$safe";test ! -e "$control" && test ! -e "$safe" || rc=1
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      health074)
        grep -q '^PASS actual Android protected pending health lifecycle' result/ui.txt || rc=1
        test -f result/native-runtime/health-summary.txt && cp result/native-runtime/health-summary.txt group-output/native-runtime/ || rc=1
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      arithmetic074)
        grep -q '^PASS actual Android UI deterministic arithmetic ownership, 18 turns, 5 exact synthetic GET' result/ui.txt || rc=1
        for f in arithmetic074-evidence.txt arithmetic074-trace.txt; do test -f "result/$f" && cp "result/$f" group-output/native-runtime/ || rc=1; done
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      aspect074)
        grep -q '^PASS ASPECT074 actual Android UI six exact map sets' result/ui.txt || rc=1
        python3 - <<'PYASPECTVERIFY' || rc=1
import json,pathlib
p=pathlib.Path('result');rows=json.loads((p/'aspect074-picker-proof.json').read_text());assert len(rows)==7 and [r['name'] for r in rows]==[f'a074-{i}.png' for i in range(1,8)]
assert all(r['source_readback_before'] and r['source_readback_before_confirm'] and r['actual_confirmed_source_selection'] and r['steps'] for r in rows)
PYASPECTVERIFY
        for f in aspect074-picker-proof.json aspect074-cases.json art-square-proof.json; do test -f "result/$f" && cp "result/$f" "group-output/native-runtime/$f.txt" || rc=1; done
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      context-handoff075)
        grep -Fq 'PASS actual Android UI unfulfilled geometry ownership, 13 turns, 2 exact synthetic GET, 1 verified GLB, 2 process restarts, prior history unchanged.' result/ui.txt || rc=1
        for f in context-handoff075-evidence.txt context-handoff075-trace.txt; do test -f "result/$f" && cp "result/$f" group-output/native-runtime/ || rc=1; done
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      unmet-choice075)
        grep -Fq 'PASS actual Android UI unresolved goal choice, draft hold, continue/discard, 3 restarts, 7 turns, zero synthetic GET.' result/ui.txt || rc=1
        for f in unmet-choice075-evidence.txt unmet-choice075-trace.txt; do test -f "result/$f" && cp "result/$f" group-output/native-runtime/ || rc=1; done
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      dated-table075)
        grep -Fq 'PASS actual Android UI dated header source comparison two exact pairs, two holds, 12 synthetic GET and local zero; owner reset.' result/ui.txt || rc=1
        for f in dated-table075-evidence.txt dated-table075-trace.txt; do test -f "result/$f" && cp "result/$f" group-output/native-runtime/ || rc=1; done
        adb logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      research-combined076)
        grep -q '^PASS actual Android UI combined research exact refresh, rollback, scalar comparison and abstention, local zero; owner reset.' result/ui.txt || rc=1
        for f in research-combined076-evidence.txt research-combined076-trace.txt; do test -s "result/$f" && test "$(wc -c < "result/$f")" -le 32768 && cp "result/$f" group-output/native-runtime/ || rc=1; done
        for caseid in triad subset rollback equal qualified grouping; do
          for part in anchor after result pair initial; do
            f="research-combined076-case-$caseid-$part.txt"
            test -s "result/native-runtime/$f" && test "$(wc -c < "result/native-runtime/$f")" -le 32768 && cp "result/native-runtime/$f" group-output/native-runtime/ || rc=1
          done
        done
        adb -s "$serial" logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        adb -s "$serial" uninstall pl.localagent.ai.bob | grep -q '^Success' || rc=1
        ;;
      table-identity076)
        grep -q '^PASS actual Android UI table identity comparison two exact pairs, two holds, 12 synthetic GET and local zero; owner reset.' result/ui.txt || rc=1
        for f in table-identity076-evidence.txt table-identity076-trace.txt; do test -s "result/$f" && test "$(wc -c < "result/$f")" -le 32768 && cp "result/$f" group-output/native-runtime/ || rc=1; done
        for caseid in differing-lot invalid-duplicate duplicate-count date-separate; do
          f="table-identity076-case-$caseid.txt"
          test -s "result/native-runtime/$f" && test "$(wc -c < "result/native-runtime/$f")" -le 32768 && cp "result/native-runtime/$f" group-output/native-runtime/ || rc=1
        done
        adb -s "$serial" logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        adb -s "$serial" uninstall pl.localagent.ai.bob | grep -q '^Success' || rc=1
        ;;
      spatialworkshop075)
        grep -q '^PASS actual final Android compact Workshop distinct offset-hole assembly' result/ui.txt || rc=1
        grep -q '^PASS final scoped independent Workshop receipt/visible choice/manual form/GLB evidence' result/ui.txt || rc=1
        for f in spatialworkshop075-verified.json spatial-workshop-host-stream.json geometry-export-proof.json spatial-workshop-default-off.xml spatial-workshop-choice-continued.xml spatial-workshop-bound-goal.xml spatial-workshop-typed.xml spatial-workshop-reviewed.xml spatial-workshop-preview.xml spatial-workshop-saved.xml spatial-workshop-choice-retired.xml spatial-workshop-retired-goal.xml spatial-workshop-disabled.xml; do
          test -f "result/$f" && test "$(wc -c < "result/$f")" -le 32768 && cp "result/$f" "group-output/native-runtime/$f.txt" || rc=1
        done
        test ! -s result/crash.log || rc=1
        ;;
      sample077-document|sample077-collection|sample077-numeric)
        arm="${name#sample077-}"
        if [ "$arm" = numeric ]; then
          grep -Fxq 'PASS unsupported numeric review unchanged; no sample or output' result/ui.txt || rc=1
        else
          grep -Fq 'PASS actual example exact output ' result/ui.txt || rc=1
          grep -Fq 'PASS actual example mismatch output ' result/ui.txt || rc=1
          grep -Fxq 'PASS cancel, old foreground owner invalidation, restart without replay/save' result/ui.txt || rc=1
          grep -Fxq 'PASS no history/media/project export before separately approved source' result/ui.txt || rc=1
          grep -Fxq 'PASS separate explicit prepare/keep exact independently verified source ZIP and restart' result/ui.txt || rc=1
          grep -Fxq "PASS native sample review $arm" result/ui.txt || rc=1
          for f in source-receipt.json matched.xml mismatch.xml; do
            test -s "result/$f" && test "$(wc -c < "result/$f")" -le 32768 && cp "result/$f" "group-output/native-runtime/$name-$f.txt" || rc=1
          done
        fi
        adb -s "$serial" logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        ;;
      lateral077)
        grep -q '^PASS_NATIVE_LATERAL077' result/ui.txt || rc=1
        adb -s "$serial" logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        python3 qa-work/lateral_spatial077/verify.py result | tee result/lateral-independent.txt
        test "${PIPESTATUS[0]}" = 0 || rc=1
        grep -Fxq 'PASS independent lateral077 actual native receipts, geometry/volume/pivot/material/contact and exact export' result/lateral-independent.txt || rc=1
        for f in verified-native.json lateral-host-stream.json lateral-glb-audit.json lateral-independent.txt lateral-default-off.xml lateral-disabled.xml lateral-gap-held.xml lateral-reviewed.xml lateral-revision-reviewed.xml lateral-initial-preview.xml lateral-revised-preview.xml lateral-saved.xml; do
          test -s "result/$f" && test "$(wc -c < "result/$f")" -le 32768 && cp "result/$f" "group-output/native-runtime/lateral077-$f.txt" || rc=1
        done
        adb -s "$serial" uninstall pl.localagent.ai.bob | grep -q '^Success' || rc=1
        ;;
      independent-anchor078)
        grep -q '^PASS actual Android independent-source ownership, failed refresh retained, explicit history, new pair and reset; exact 12 GET local zero.' result/ui.txt || rc=1
        test -s result/anchor077-proof.txt && test -s result/native-runtime/anchor077-pre-reset.txt || rc=1
        cmp result/anchor077-proof.txt result/native-runtime/anchor077-proof.txt || rc=1
        test "$(wc -l < result/anchor077-trace.txt)" = 12 || rc=1
        for f in anchor077-proof.txt anchor077-trace.txt; do test -s "result/$f" && test "$(wc -c < "result/$f")" -le 32768 && cp "result/$f" group-output/native-runtime/ || rc=1; done
        test "$(wc -c < result/native-runtime/anchor077-pre-reset.txt)" -le 32768 && cp result/native-runtime/anchor077-pre-reset.txt group-output/native-runtime/ || rc=1
        adb -s "$serial" logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        printf 'crash_log_bytes=%s\n' "$(wc -c < result/crash.log)" > group-output/native-runtime/anchor078-crash-size.txt
        adb -s "$serial" uninstall pl.localagent.ai.bob | grep -q '^Success' || rc=1
        ;;
      claim-copy078)
        grep -q '^PASS actual Android copied-source bounded complementary query, contradiction,429 no fallback, duplicate no reread, unknown scope hold, local zero; exact 19 GET.' result/ui.txt || rc=1
        test -s result/native-runtime/claim-copy078-summary.txt || rc=1
        test "$(wc -l < result/claim-copy078-trace.txt)" = 19 || rc=1
        for f in claim-copy078-summary.txt claim-copy078-copy-opposing-later.txt claim-copy078-conflict-present.txt claim-copy078-copy-unavailable.txt claim-copy078-copy-same-only.txt claim-copy078-unknown-provider-scope.txt; do
          test -s "result/native-runtime/$f" && test "$(wc -c < "result/native-runtime/$f")" -le 32768 && cp "result/native-runtime/$f" group-output/native-runtime/ || rc=1
        done
        test -s result/claim-copy078-trace.txt && test "$(wc -c < result/claim-copy078-trace.txt)" -le 32768 && cp result/claim-copy078-trace.txt group-output/native-runtime/ || rc=1
        adb -s "$serial" logcat -d -b crash > result/crash.log || rc=1
        test ! -s result/crash.log || rc=1
        printf 'crash_log_bytes=%s\n' "$(wc -c < result/crash.log)" > group-output/native-runtime/claim078-crash-size.txt
        adb -s "$serial" uninstall pl.localagent.ai.bob | grep -q '^Success' || rc=1
        ;;
      *) ;;
    esac
  fi
  if [[ "$name" = required_context072 && "$rc" = 0 ]]; then
    if ! grep -q '^PASS actual Android UI combined context and current owner:' result/ui.txt || ! grep -q '^PASS actual Android UI synthetic transport:' result/ui.txt; then rc=1; fi
  fi
  set -e
  adb logcat -d -s AndroidRuntime:E > result/android-runtime.log || true
  echo "$name ui=$rc" | tee -a group-output/status.txt
  if [ "$rc" != "0" ]; then test_failed=1; fi
  mv result "group-output/$name"
done
if [[ "$BOB_RUNTIME" = apps ]]; then
  # Actual generated native APKs are synthetic only, built from the
  # audited fixed templates, never from test/customer workspace code.
  # No injection, no remote generator, no Bob release signing key.
  if [ -n "${JAVA_HOME_21_X64:-}" ]; then export JAVA_HOME="$JAVA_HOME_21_X64"; export PATH="$JAVA_HOME/bin:$PATH"; fi
  adb shell am force-stop pl.localagent.ai.bob
  export BOB_COMPOSE_QA_DIR=/tmp/QA-COMPOSE-ONLY
  mkdir -p result
  set +e
  python3 qa-work/build_nativecompose069.py 2>&1 | tee result/build.txt
  build_rc=${PIPESTATUS[0]}
  if [ "$build_rc" = 0 ]; then
    python3 qa-work/android_nativecompose069.py 2>&1 | tee result/ui.txt
    native_rc=${PIPESTATUS[0]}
  else
    native_rc=1
  fi
  set -e
  echo "native_compose_function069 build=$build_rc ui=$native_rc" | tee -a group-output/status.txt
  if [ "$build_rc" != 0 ] || [ "$native_rc" != 0 ]; then test_failed=1; fi
  mv result group-output/native_compose_function069
  export BOB_DOCX_QA_APK=/tmp/QA-DOCX-ONLY.apk
  mkdir -p result
  set +e
  python3 qa-work/build_docxviewer069.py 2>&1 | tee result/build.txt
  build_rc=${PIPESTATUS[0]}
  if [ "$build_rc" = 0 ]; then
    adb shell cmd statusbar collapse || true
    python3 qa-work/android_docxviewer069.py 2>&1 | tee result/ui.txt
    native_rc=${PIPESTATUS[0]}
  else
    native_rc=1
  fi
  set -e
  echo "docxviewer069 build=$build_rc ui=$native_rc" | tee -a group-output/status.txt
  if [ "$build_rc" != 0 ] || [ "$native_rc" != 0 ]; then test_failed=1; fi
  mv result group-output/docxviewer069
fi
mv group-output result
test "$test_failed" = 0
