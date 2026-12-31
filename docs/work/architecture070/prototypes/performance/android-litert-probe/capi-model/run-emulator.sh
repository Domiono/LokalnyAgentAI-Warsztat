#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
mkdir -p build/logs
test -c /dev/kvm
# Standard disposable x86 runner; no external user device.
sudo chmod a+rw /dev/kvm
host_available="$(awk '/^MemAvailable:/{print $2}' /proc/meminfo)"
test "$host_available" -ge 8500000
export ANDROID_USER_HOME="$RUNNER_TEMP/litert-model-user"
export ANDROID_AVD_HOME="$RUNNER_TEMP/litert-model-avd"
mkdir -p "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
printf 'no\n' | avdmanager create avd --force -n litertmodel -p "$ANDROID_AVD_HOME/litertmodel.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
emulator -avd litertmodel -memory 6144 -partition-size 12000 -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none >build/logs/emulator.log 2>&1 &
ep=$!
trap 'kill "$ep" 2>/dev/null || true; wait "$ep" || true' EXIT
timeout 150 adb wait-for-device
for i in $(seq 1 90); do
  if [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; then break; fi
  sleep 4
done
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1
export ANDROID_SERIAL="$(adb get-serialno)"
[[ "$ANDROID_SERIAL" =~ ^emulator-[0-9]+$ ]]
test "$(adb shell getprop ro.product.cpu.abi | tr -d '\r')" = x86_64
adb shell getprop ro.build.version.sdk | tee build/logs/api.txt
# Check actual guest capacity before downloading any model weights.
guest_available="$(adb shell "awk '/^MemAvailable:/{print \$2}' /proc/meminfo" | tr -d '\r')"
printf 'guest_available_kb=%s\n' "$guest_available" > build/logs/preflight.txt
test "$guest_available" -ge 5033165
adb shell df -k /data | tee -a build/logs/preflight.txt
guest_disk="$(adb shell 'df -k /data | tail -1' | tr -d '\r' | awk '{print $4}')"
test "$guest_disk" -ge 5000000
adb install build/probe.apk
adb shell run-as pl.bob.capimodel mkdir -p files
bash acquire-model.sh
# Transfer only verified model and synthetic request data into disposable app UID.
timeout 300 adb exec-in "run-as pl.bob.capimodel sh -c 'cat > files/gemma-4-E4B-it.litertlm'" < build/gemma-4-E4B-it.litertlm
adb exec-in "run-as pl.bob.capimodel sh -c 'cat > files/requests.json'" < requests.json
adb shell run-as pl.bob.capimodel sha256sum files/gemma-4-E4B-it.litertlm | tr -d '\r' | tee build/logs/guest-model-proof.txt
grep -Fx '5fe10535721076d52470ace26f54952b1648fbbaf5e56f707e5432a74dc5bd1d  files/gemma-4-E4B-it.litertlm' build/logs/guest-model-proof.txt
guest_request="$(adb shell run-as pl.bob.capimodel sha256sum files/requests.json | tr -d '\r' | awk '{print $1}')"
test "$guest_request" = "$(sha256sum requests.json | awk '{print $1}')"
# Release duplicate host copy as soon as exact guest digest is established. No artifact.
rm -f build/gemma-4-E4B-it.litertlm
adb logcat -c
set +e
timeout 2800 python supervise.py >build/logs/supervise.log 2>&1
rc=$?
set -e
adb exec-out run-as pl.bob.capimodel cat files/results.jsonl > build/logs/results.jsonl || true
adb logcat -d -b crash >build/logs/crash.txt || true
adb shell am force-stop pl.bob.capimodel
! adb shell pidof pl.bob.capimodel:worker | grep -q '[0-9]'
adb uninstall pl.bob.capimodel
cat build/logs/supervise.log
if [ "$rc" = 0 ] && [ ! -s build/logs/crash.txt ]; then
 python evaluate.py build/logs/results.jsonl build/logs/supervision.json | tee build/logs/evaluation.json
else
 echo 'Actual model run HOLD; retain partial proof; no retry.'
 exit 1
fi
