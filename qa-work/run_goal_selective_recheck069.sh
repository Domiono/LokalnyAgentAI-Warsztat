#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
app=$(realpath "${1:?pass exact disposable QA APK}")
tmp=$(mktemp -d)
remote_app=/data/local/tmp/bob-goal_selective_recheck069.apk;remote_test=/data/local/tmp/bob-goal_selective_recheck-test069.apk
trap 'adb shell rm -f "$remote_app" "$remote_test" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/dex"
AJ="$ANDROID_HOME/platforms/android-35/android.jar";j="$here/bob-android/vendor/jsoup-1.24.1.jar"
echo 'fabbb4aaf7fb5340aed0613826ecd110427999d765d8e0367cedde2950d7097c  '"$j" | sha256sum -c
javac -source 8 -target 8 -encoding UTF-8 -cp "$AJ:$j" -sourcepath "$here/bob-android/src" -d "$tmp/classes" "$here/bob-android/TestGoalSelectiveRecheck069.java"
jar cf "$tmp/test.jar" -C "$tmp/classes" pl/localagent/ai/TestGoalSelectiveRecheck069.class
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 28 --lib "$AJ" --output "$tmp/dex" "$tmp/test.jar"
(cd "$tmp/dex" && zip "$tmp/test.apk" classes.dex)
adb push "$app" "$remote_app";adb push "$tmp/test.apk" "$remote_test";adb shell chmod 444 "$remote_app" "$remote_test"
adb shell "CLASSPATH=$remote_app:$remote_test app_process /system/bin pl.localagent.ai.TestGoalSelectiveRecheck069"
