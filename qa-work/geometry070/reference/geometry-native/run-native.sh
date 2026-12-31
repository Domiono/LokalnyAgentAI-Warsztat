#!/usr/bin/env bash
set -euo pipefail
: "${ANDROID_HOME:?SDK path required}"
: "${BOB_GEOMETRY_QA_DIR:?build path required}"
: "${RESULT_DIR:?result path required}"
out="$BOB_GEOMETRY_QA_DIR"; result="$RESULT_DIR"; mkdir -p "$result"
tool="$ANDROID_HOME/build-tools/36.0.0"
keydir="$(mktemp -d)"; trap 'rm -rf "$keydir"' EXIT
pw="$(openssl rand -hex 18)"
keytool -genkeypair -alias qa -keyalg RSA -keysize 2048 -validity 10 -dname 'CN=Geometry QA only' -keystore "$keydir/qa.p12" -storetype PKCS12 -storepass "$pw" -keypass "$pw" >/dev/null 2>&1
"$tool/apksigner" sign --ks "$keydir/qa.p12" --ks-pass "pass:$pw" --ks-key-alias qa --out "$out/Geometry-QA.apk" "$out/aligned.apk"
"$tool/apksigner" verify --verbose --print-certs "$out/Geometry-QA.apk" > "$result/apk-signature.txt"
"$tool/aapt2" dump badging "$out/Geometry-QA.apk" > "$result/apk-badging.txt"
! grep -q '^uses-permission:' "$result/apk-badging.txt"
(cd "$out"; sha256sum Geometry-QA.apk) > "$result/apk-sha.txt"
test "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" = 35
adb get-serialno | grep -q '^emulator-'
adb shell dumpsys webviewupdate > "$result/webview.txt"
# Network disabled for disposable synthetic job; no physical-device commands.
adb shell svc wifi disable
adb shell svc data disable
adb shell settings get global airplane_mode_on > "$result/airplane.txt"
adb shell dumpsys connectivity | grep -i "Active default network" > "$result/connectivity.txt" || true
adb install -r "$out/Geometry-QA.apk" > "$result/install.txt"
grep -q Success "$result/install.txt"
adb logcat -c
adb shell ps -A -o PID,ARGS > "$result/process-baseline.txt"
timeout 200 adb shell am instrument -w -r pl.localagent.ai.geometryqa/pl.localagent.ai.GeometrySmoke070 > "$result/native.txt" 2>&1 &
instrument=$!
# Independent snapshot evidence: host and WebView isolated process memory,
# not a hard aggregate peak and not a physical S25 measurement.
while kill -0 "$instrument" 2>/dev/null; do
  {
    echo "SAMPLE $(date +%s%N)"
    adb shell ps -A -o PID,ARGS | tr -d '\r' | grep -E 'geometryqa|webview.*sandboxed_process|chromium.*sandboxed_process' || true
    for pid in $(adb shell ps -A -o PID,ARGS | tr -d '\r' | awk '/geometryqa|webview.*sandboxed_process|chromium.*sandboxed_process/{print $1}' | grep -E '^[0-9]+$'); do
      echo "PID $pid"; adb shell dumpsys meminfo "$pid" | grep -E 'MEMINFO in pid|TOTAL PSS|TOTAL RSS|TOTAL:' || true
      adb shell dumpsys cpuinfo | grep -E " $pid/|$pid/" || true
    done
  } >> "$result/process-samples.txt"
  sleep .5
done
wait "$instrument"
adb logcat -d -s BobGeometry070 chromium AndroidRuntime > "$result/android-log.txt"
cat "$result/native.txt"
grep -q '^INSTRUMENTATION_CODE: -1' "$result/native.txt"
grep -q 'PASS_GEOMETRY_NATIVE_070' "$result/native.txt"
for case in ring-before ring-after cup-before cup-after joined-before joined-after; do grep -q "PASS $case receipt=" "$result/native.txt"; done
for case in 'native secure origin and CSP untrusted inline script blocked' 'disabled/active-model/hash tamper rejected' 'held wrong independent ray' 'held immediate cancel' 'held cancel-after-real-verification' 'held host-deadline'; do grep -q "PASS $case" "$result/native.txt"; done
test "$(grep -c 'PASS stale callback suppressed' "$result/native.txt")" -ge 2
test "$(grep -c 'PASS cup-after receipt=' "$result/native.txt")" -ge 2
! grep -q 'FAIL_GEOMETRY_NATIVE_070' "$result/native.txt"
# Require at least one sampled renderer and real PSS value as evidence, not infer by APK size.
grep -Eq 'webview.*sandboxed_process|chromium.*sandboxed_process' "$result/process-samples.txt"
grep -Eq 'TOTAL PSS:|TOTAL:' "$result/process-samples.txt"
echo 'PASS actual emulator WebView geometry native transport, exact receipts, no project write' > "$result/status.txt"
