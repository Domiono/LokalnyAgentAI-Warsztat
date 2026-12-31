#!/usr/bin/env bash
# Actual Android-runtime bitmap-cache lifecycle, synthetic images only.
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tmp=$(mktemp -d)
remote=/data/local/tmp/bob-previewsuspend065-test.apk
trap 'adb shell rm -f "$remote" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/dex"
javac -source 8 -target 8 -encoding UTF-8 -cp "$ANDROID_HOME/platforms/android-35/android.jar" \
    -sourcepath "$here/bob-android/src" -d "$tmp/classes" \
    "$here/bob-android/TestPreviewSuspend065.java" \
    "$here/bob-android/TestPreviewBudget059.java"
jar cf "$tmp/classes.jar" -C "$tmp/classes" .
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 28 --output "$tmp/dex" "$tmp/classes.jar"
(cd "$tmp/dex" && zip "$tmp/test.apk" classes.dex)
adb push "$tmp/test.apk" "$remote"
adb shell chmod 444 "$remote"
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestPreviewBudget059"
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestPreviewSuspend065"
