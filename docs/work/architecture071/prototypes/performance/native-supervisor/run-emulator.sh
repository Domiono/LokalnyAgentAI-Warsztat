#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
mkdir -p build/logs
export ANDROID_USER_HOME="$RUNNER_TEMP/supervisor-android-user"
export ANDROID_AVD_HOME="$RUNNER_TEMP/supervisor-android-avd"
mkdir -p "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
test -c /dev/kvm
echo no | avdmanager create avd --force -n supervisor071 -p "$ANDROID_AVD_HOME/supervisor071.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
emulator -avd supervisor071 -memory 4096 -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none >"$RUNNER_TEMP/supervisor-emulator.log" 2>&1 &
ep=$!
trap 'kill "$ep" || true; tail -100 "$RUNNER_TEMP/supervisor-emulator.log" >build/logs/emulator.txt || true' EXIT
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
timeout 110 adb shell am instrument -w -r pl.bob.supervisorprobe/.ProbeTest 2>&1 |tee build/logs/instrumentation.txt
rc=${PIPESTATUS[0]}
set -e
echo "$rc" >build/logs/instrumentation-exit.txt
adb shell cat /proc/meminfo >build/logs/guest-after.txt || true
adb logcat -d -b crash >build/logs/crash.txt || true
adb shell ps -A -o PID,PPID,NAME >build/logs/processes-after.txt || true
# No force-stop before collecting real result/absence evidence.
test "$rc" = 0
python3 verify_proof.py build/logs/instrumentation.txt >build/logs/verified.json
test ! -s build/logs/crash.txt
if grep -E 'libbob_(owned_sup|qa_worker)' build/logs/processes-after.txt;then echo 'Synthetic native process still resident';exit 1;fi
adb shell am force-stop pl.bob.supervisorprobe
echo 'PASS actual API35 x86_64 emulator app-private ART supervisor synthetic cases, ARM64 crosslink only' >build/logs/status.txt
