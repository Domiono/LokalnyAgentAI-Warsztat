#!/usr/bin/env bash
# Called by the common final release Android UI matrix on one fresh owned API35 x86_64 guest.
set -euo pipefail
: "${ANDROID_HOME:?exact final SDK root required}"
test "${BOB_DISPOSABLE_HISTORY:-}" = 1
test "${ANDROID_SERIAL:-}" = emulator-5554
sdk="$(realpath -e -- "$ANDROID_HOME")"
adb="$sdk/platform-tools/adb"
test -f "$adb" && test -x "$adb" && test ! -L "$adb" && test "$(realpath -e -- "$adb")" = "$adb" || { echo "HOLD exact path/ownership condition failed" >&2; exit 1; }
export PATH="$sdk/platform-tools:$PATH"
test "$(timeout 20 "$adb" -s "$ANDROID_SERIAL" emu avd name | tr -d '\r')" = "$(printf 'bobqa\nOK')"
test "$(timeout 20 "$adb" devices | awk 'NR>1 && NF{print $1}')" = "$ANDROID_SERIAL" || { echo "HOLD exact path/ownership condition failed" >&2; exit 1; }
test "$("$adb" -s "$ANDROID_SERIAL" shell getprop ro.build.version.sdk | tr -d '\r')" = 35
test "$("$adb" -s "$ANDROID_SERIAL" shell getprop ro.product.cpu.abi | tr -d '\r')" = x86_64
"$adb" -s "$ANDROID_SERIAL" shell cmd connectivity airplane-mode enable
"$adb" -s "$ANDROID_SERIAL" shell svc wifi disable
"$adb" -s "$ANDROID_SERIAL" shell svc data disable
test "$("$adb" -s "$ANDROID_SERIAL" shell settings get global airplane_mode_on | tr -d '\r')" = 1
test "$("$adb" -s "$ANDROID_SERIAL" shell settings get global wifi_on | tr -d '\r')" = 0
export BOB_SPATIAL_WORKSHOP075_FINAL=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/bob-python:$PWD/qa-work:$PWD/qa-work/spatial-workshop075-final"
timeout 1500 python3 qa-work/spatial-workshop075-final/android_spatialworkshop075.py
"$adb" -s "$ANDROID_SERIAL" logcat -d -b crash > result/crash.log
test ! -s result/crash.log
python3 qa-work/spatial-workshop075-final/verify_spatialworkshop075.py result
