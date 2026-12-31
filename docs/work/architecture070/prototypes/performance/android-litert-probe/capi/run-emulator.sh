#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
mkdir -p build/logs
test -c /dev/kvm
sudo chmod a+rw /dev/kvm
export ANDROID_USER_HOME="$RUNNER_TEMP/litert-capi-user"
export ANDROID_AVD_HOME="$RUNNER_TEMP/litert-capi-avd"
mkdir -p "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
printf 'no\n' | avdmanager create avd --force -n litertcapi -p "$ANDROID_AVD_HOME/litertcapi.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
emulator -avd litertcapi -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none >build/logs/emulator.log 2>&1 &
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
# Only a new disposable emulator directory, containing two exact executables.
adb shell 'mkdir /data/local/tmp/bob-litert-capi070'
adb push build/x86_64/c-api-probe build/x86_64/liblitert-lm.so /data/local/tmp/bob-litert-capi070/
adb shell chmod 755 /data/local/tmp/bob-litert-capi070/c-api-probe
adb logcat -c
for i in 1 2; do
 timeout 45 adb shell 'cd /data/local/tmp/bob-litert-capi070 && LD_LIBRARY_PATH=. ./c-api-probe' | tee -a build/logs/native.txt
done
adb logcat -d -b crash >build/logs/crash.txt
python verify_native.py build/logs/native.txt build/logs/crash.txt
adb shell rm -rf /data/local/tmp/bob-litert-capi070
