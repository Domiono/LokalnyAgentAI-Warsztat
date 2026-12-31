#!/usr/bin/env bash
# Actual Android-runtime loopback transfer exercise, no APK signing or model downloads.
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tmp=$(mktemp -d)
remote=/data/local/tmp/bob-modeltransfer065-test.apk
trap 'adb shell rm -f "$remote" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/dex"
javac -source 8 -target 8 -encoding UTF-8 -cp "$ANDROID_HOME/platforms/android-35/android.jar" -d "$tmp/classes" \
    "$here/bob-android/src/pl/localagent/ai/ModelProfiles.java" \
    "$here/bob-android/src/pl/localagent/ai/ModelTransfer065.java" \
    "$here/bob-android/TestModelTransfer065.java"
jar cf "$tmp/classes.jar" -C "$tmp/classes" .
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 28 --output "$tmp/dex" "$tmp/classes.jar"
(cd "$tmp/dex" && zip "$tmp/test.apk" classes.dex)
adb push "$tmp/test.apk" "$remote"
adb shell chmod 444 "$remote"
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestModelTransfer065"
