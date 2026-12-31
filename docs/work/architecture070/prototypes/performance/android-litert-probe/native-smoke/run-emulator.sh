#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
mkdir -p build/logs
test -c /dev/kvm
# Disposable hosted runner only; no other computer/emulator.
sudo chmod a+rw /dev/kvm
export ANDROID_USER_HOME="$RUNNER_TEMP/litert-native-user"
export ANDROID_AVD_HOME="$RUNNER_TEMP/litert-native-avd"
mkdir -p "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
printf 'no\n' | avdmanager create avd --force -n litertnative -p "$ANDROID_AVD_HOME/litertnative.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
emulator -avd litertnative -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none >build/logs/emulator.log 2>&1 &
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
adb install build/probe.apk
adb logcat -c
set +e
timeout 120 adb shell am instrument -w -r pl.bob.probe/.ProbeTest >build/logs/instrumentation.txt 2>&1
rc=$?
set -e
adb logcat -d -b crash >build/logs/crash.txt || true
# Always remove only the disposable probe; no installed Bob/user application.
adb shell am force-stop pl.bob.probe
! adb shell pidof pl.bob.probe:worker | grep -q '[0-9]'
adb uninstall pl.bob.probe
cat build/logs/instrumentation.txt
test "$rc" = 0
python verify_instrumentation.py build/logs/instrumentation.txt
