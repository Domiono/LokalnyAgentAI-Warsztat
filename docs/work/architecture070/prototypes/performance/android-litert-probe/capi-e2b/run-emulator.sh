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
export ANDROID_USER_HOME="$RUNNER_TEMP/litert-e2b-user"
export ANDROID_AVD_HOME="$RUNNER_TEMP/litert-e2b-avd"
mkdir -p "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
printf 'no\n' | avdmanager create avd --force -n literte2b -p "$ANDROID_AVD_HOME/literte2b.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
emulator -avd literte2b -memory 6144 -partition-size 12000 -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none >build/logs/emulator.log 2>&1 &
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
test "$guest_available" -ge 3984589
adb shell df -k /data | tee -a build/logs/preflight.txt
guest_disk="$(adb shell 'df -k /data | tail -1' | tr -d '\r' | awk '{print $4}')"
test "$guest_disk" -ge 5000000
adb install build/probe.apk
adb shell run-as pl.bob.capie2b mkdir -p files
# Test real private binary ingress and process telemetry before any model download.
printf 'bob-e2b-ingress-v1\n' > build/ingress.txt
adb exec-in "run-as pl.bob.capie2b sh -c 'cat > files/ingress.txt'" < build/ingress.txt
adb shell run-as pl.bob.capie2b sha256sum files/ingress.txt | tr -d '\r' | tee build/logs/ingress-proof.txt
test "$(awk '{print $1}' build/logs/ingress-proof.txt)" = "$(sha256sum build/ingress.txt | awk '{print $1}')"
adb shell run-as pl.bob.capie2b rm files/ingress.txt
adb logcat -c
timeout 110 python supervise.py --preflight >build/logs/preflight-supervise.log 2>&1
adb logcat -d -b crash >build/logs/preflight-crash.txt
test ! -s build/logs/preflight-crash.txt
adb shell am force-stop pl.bob.capie2b
! adb shell pidof pl.bob.capie2b:worker | grep -q '[0-9]'
! adb shell pidof pl.bob.capie2b | grep -q '[0-9]'
bash acquire-model.sh
# Transfer only verified model and synthetic request data into disposable app UID.
timeout 300 adb exec-in "run-as pl.bob.capie2b sh -c 'cat > files/gemma-4-E2B-it.litertlm'" < build/gemma-4-E2B-it.litertlm
adb exec-in "run-as pl.bob.capie2b sh -c 'cat > files/requests.json'" < requests.json
adb shell run-as pl.bob.capie2b sha256sum files/gemma-4-E2B-it.litertlm | tr -d '\r' | tee build/logs/guest-model-proof.txt
read -r guest_sha guest_file < build/logs/guest-model-proof.txt
test "$guest_sha" = '3bbd6af6e175fec302cf1a0ebbbf13a0dd15a446215e20abec980042d9f27415'
test "$guest_file" = 'files/gemma-4-E2B-it.litertlm'
guest_request="$(adb shell run-as pl.bob.capie2b sha256sum files/requests.json | tr -d '\r' | awk '{print $1}')"
test "$guest_request" = "$(sha256sum requests.json | awk '{print $1}')"
# Release duplicate host copy as soon as exact guest digest is established. No artifact.
rm -f build/gemma-4-E2B-it.litertlm
adb logcat -c
set +e
timeout 2800 python supervise.py >build/logs/supervise.log 2>&1
rc=$?
set -e
adb exec-out run-as pl.bob.capie2b cat files/results.jsonl > build/logs/results.jsonl || true
adb logcat -d -b crash >build/logs/crash.txt || true
adb shell am force-stop pl.bob.capie2b
! adb shell pidof pl.bob.capie2b:worker | grep -q '[0-9]'
adb uninstall pl.bob.capie2b
cat build/logs/supervise.log
if [ "$rc" = 0 ] && [ ! -s build/logs/crash.txt ]; then
 python evaluate.py build/logs/results.jsonl build/logs/supervision.json | tee build/logs/evaluation.json
else
 echo 'Actual model run HOLD; retain partial proof; no retry.'
 exit 1
fi
