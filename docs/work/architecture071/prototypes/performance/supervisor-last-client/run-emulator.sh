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
trap 'adb logcat -d -b crash >build/logs/crash.txt 2>/dev/null || true; adb shell ps -A -o PID,PPID,NAME 2>/dev/null |grep -E "(^ *PID|pl\.bob\.supervisorprobe|libbob_(owned_s|qa_work))" >build/logs/processes-final-observed.txt || true; kill "$ep" || true; tail -100 "$RUNNER_TEMP/supervisor-lease-emulator.log" >build/logs/emulator.txt || true' EXIT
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
# No instrumentation / bound observer. Only the shell reads fixed private records.
adb shell am start -W -n pl.bob.supervisorprobe/.LastClientActivity >build/logs/launch.txt
grep -q 'Status: ok' build/logs/launch.txt
wait_record() {
 local name="$1" out="$2" kind="$3"
 local deadline=$((SECONDS+25))
 while (( SECONDS < deadline ));do
  # adb exec-out can report zero and emit remote cat's stderr as stdout.
  # Accept only actual signed fixed-kind bytes (same parser as final gate).
  if timeout 3 adb exec-out run-as pl.bob.supervisorprobe cat files/"$name" >"$out.tmp" 2>"$out.stderr.tmp" && python3 check_record.py "$out.tmp" "$kind" >/dev/null 2>&1;then
   mv "$out.tmp" "$out";rm -f "$out.stderr.tmp";return 0
  fi
  # Preserve bounded last failed polling response even if native record never appears.
  head -c 32768 "$out.tmp" >"$out.poll-last.txt"
  head -c 4096 "$out.stderr.tmp" >"$out.poll-stderr.txt"
  sleep .1
 done
 rm -f "$out.tmp" "$out.stderr.tmp";return 1
}
# Capture before snapshot while sole client is still bound; missing snapshot is HOLD.
wait_record last-ready071.json build/logs/ready.json ready
adb shell ps -A -o PID,PPID,NAME |grep -E '(^ *PID|pl\.bob\.supervisorprobe|libbob_(owned_s|qa_work))' >build/logs/processes-before.txt
wait_record last-final071.json build/logs/final.json final
# No force-stop before this independent exact native/process absence proof.
adb shell ps -A -o PID,PPID,NAME |grep -E '(^ *PID|pl\.bob\.supervisorprobe|libbob_(owned_s|qa_work))' >build/logs/processes-after.txt
adb shell cat /proc/meminfo >build/logs/guest-after.txt
adb logcat -d -b crash >build/logs/crash.txt
python3 verify_last_client.py build/logs/ready.json build/logs/final.json build/logs/processes-before.txt build/logs/processes-after.txt >build/logs/verified.json
test ! -s build/logs/crash.txt
adb shell am force-stop pl.bob.supervisorprobe
echo 'PASS actual API35 x86_64 last client died, no observer binder/process, signed durable surviving-owner waitpid receipt; ARM64 crosslink only; owner-death HOLD unchanged' >build/logs/status.txt
