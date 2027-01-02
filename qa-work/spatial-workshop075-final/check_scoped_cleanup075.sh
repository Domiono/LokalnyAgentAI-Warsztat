#!/usr/bin/env bash
# Separate final release cleanup verification, absolute SDK platform-tools path.
set -euo pipefail
: "${ANDROID_HOME:?exact final SDK root required}"
: "${RUNNER_TEMP:?exact runner temp required}"
proof="${1:?result proof directory}"
sdk="$(realpath -e -- "$ANDROID_HOME")"
adb="$sdk/platform-tools/adb"
test -f "$adb" && test -x "$adb" && test ! -L "$adb" || { echo "HOLD exact path/ownership condition failed" >&2; exit 1; }
test "$(realpath -e -- "$adb")" = "$adb"
test -f "$proof/android-runtime.log" && test ! -L "$proof/android-runtime.log" || { echo "HOLD exact path/ownership condition failed" >&2; exit 1; }
grep -Eq '^PASS exact own emulator serial emulator-5554 process group [0-9]+ exited and reaped \(wait=(0|143)\), disposable guest paths absent$' "$proof/android-runtime.log"
test ! -e "$RUNNER_TEMP/bob-android-user" && test ! -L "$RUNNER_TEMP/bob-android-user" || { echo "HOLD exact path/ownership condition failed" >&2; exit 1; }
test ! -e "$RUNNER_TEMP/bob-android-avd" && test ! -L "$RUNNER_TEMP/bob-android-avd" || { echo "HOLD exact path/ownership condition failed" >&2; exit 1; }
devices="$(timeout 20 "$adb" devices)"
test "$(printf '%s\n' "$devices" | head -1 | tr -d '\r')" = 'List of devices attached'
test -z "$(printf '%s\n' "$devices" | awk 'NR>1 && $1=="emulator-5554"{print $1}')" || { echo "HOLD exact path/ownership condition failed" >&2; exit 1; }
printf 'PASS exact SDK platform-tools absolute adb verifies scoped emulator absent; helper reaped owned guest\n'
