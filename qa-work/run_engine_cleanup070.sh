#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tmp=$(mktemp -d)
remote=/data/local/tmp/bob-enginecleanup070-test.apk
trap 'adb shell rm -f "$remote" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/dex"
AJ="$ANDROID_HOME/platforms/android-35/android.jar"
javac -source 8 -target 8 -encoding UTF-8 -cp "$AJ" -sourcepath "$here/bob-android/src" -d "$tmp/classes" "$here/bob-android/TestEngineCleanup070.java"
jar cf "$tmp/classes.jar" -C "$tmp/classes" .
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 28 --lib "$AJ" --output "$tmp/dex" "$tmp/classes.jar"
(cd "$tmp/dex" && zip "$tmp/test.apk" classes.dex)
adb push "$tmp/test.apk" "$remote"
adb shell chmod 444 "$remote"
timeout 45 adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestEngineCleanup070"
