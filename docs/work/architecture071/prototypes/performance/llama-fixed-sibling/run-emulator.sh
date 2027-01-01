#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
mkdir -p build/logs
export ANDROID_USER_HOME="$RUNNER_TEMP/supervisor-lease-android-user"
export ANDROID_AVD_HOME="$RUNNER_TEMP/supervisor-lease-android-avd"
mkdir -p "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
test -c /dev/kvm
echo no | avdmanager create avd --force -n supervisorlease071 -p "$ANDROID_AVD_HOME/supervisorlease071.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
emulator -avd supervisorlease071 -memory 4096 -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none >"$RUNNER_TEMP/supervisor-lease-emulator.log" 2>&1 &
ep=$!
trap 'kill "$ep" || true; tail -100 "$RUNNER_TEMP/supervisor-lease-emulator.log" >build/logs/emulator.txt || true' EXIT
timeout 150 adb wait-for-device
for i in $(seq 1 90);do test "$(adb shell getprop sys.boot_completed | tr -d "\r")" = 1 && break;sleep 4;done
test "$(adb shell getprop sys.boot_completed | tr -d "\r")" = 1
adb get-serialno |grep -q '^emulator-'
adb shell getprop ro.build.version.sdk |tee build/logs/api.txt
grep -qx '35' build/logs/api.txt
adb shell getprop ro.product.cpu.abi |tr -d '\r'|tee build/logs/abi.txt
grep -qx 'x86_64' build/logs/abi.txt
adb shell cat /proc/meminfo >build/logs/guest-before.txt
adb install build/probe.apk
adb logcat -c
set +e
timeout 65 adb shell am instrument -w -r pl.bob.supervisorprobe/.ModelProbeTest 2>&1 |tee build/logs/instrumentation.txt
rc=${PIPESTATUS[0]}
set -e
echo "$rc" >build/logs/instrumentation-exit.txt
for mode in version invalid;do
 for name in journal.json control.log engine071.log;do
  adb exec-out run-as pl.bob.supervisorprobe cat cache/"${mode}071"/"$name" >"build/logs/$mode-$name" 2>/dev/null || true
 done
done

adb shell cat /proc/meminfo >build/logs/guest-after.txt
adb logcat -d -b crash >build/logs/crash.txt
adb shell ps -A -o PID,PPID,NAME | grep -E "(^ *PID|pl\.bob\.supervisorprobe|libbob_model_sup|libagent_server)" >build/logs/processes-after.txt
grep -q "^ *PID" build/logs/processes-after.txt
grep -q "^MemAvailable:" build/logs/guest-after.txt
# No force-stop before collecting real result/absence evidence.
test "$rc" = 0
python3 verify_model_probe.py build/logs/instrumentation.txt >build/logs/verified.json
python3 - <<'PY2'
from pathlib import Path
import json
p=Path('build/logs');d=json.loads((p/'verified.json').read_text())
for r in d['proof']['cases']:
 mode=r['mode'];assert json.loads((p/(mode+'-journal.json')).read_text())==r
 assert (p/(mode+'-control.log')).read_text()==r['receipt']
 assert (p/(mode+'-engine071.log')).read_text()==r['engine_log']
print('PASS independent exact app-private durable journal/native receipt/engine log readbacks')
PY2

test ! -s build/logs/crash.txt
if grep -E 'libbob_model_sup|libagent_server' build/logs/processes-after.txt;then echo 'Synthetic native process still resident';exit 1;fi
adb shell am force-stop pl.bob.supervisorprobe
echo 'PASS actual API35 x86_64 pinned llama-server version and invalid-model exact generation waitpid; no weights, ARM64 static/crosslink only, owner-death HOLD unchanged' >build/logs/status.txt
