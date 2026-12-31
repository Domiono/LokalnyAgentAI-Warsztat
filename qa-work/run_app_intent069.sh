#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
app=$(realpath "${1:?pass exact disposable QA APK}")
tmp=$(mktemp -d)
remote_app=/data/local/tmp/bob-app-intent069.apk;remote_test=/data/local/tmp/bob-app-intent-parity069.apk
trap 'adb shell rm -f "$remote_app" "$remote_test" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/dex"
AJ="$ANDROID_HOME/platforms/android-35/android.jar"
# Compile only test class against current sources, then remove all compiled
# provider classes: runtime resolves AppIntent069 from exact disposable APK.
javac -source 8 -target 8 -encoding UTF-8 -cp "$AJ" -sourcepath "$here/bob-android/src" -d "$tmp/classes" "$here/bob-android/TestAppIntent069.java"
jar cf "$tmp/test.jar" -C "$tmp/classes" pl/localagent/ai/TestAppIntent069.class
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 28 --lib "$AJ" --output "$tmp/dex" "$tmp/test.jar"
(cd "$tmp/dex" && zip "$tmp/test.apk" classes.dex)
adb push "$app" "$remote_app";adb push "$tmp/test.apk" "$remote_test";adb shell chmod 444 "$remote_app" "$remote_test"
adb shell "CLASSPATH=$remote_app:$remote_test app_process /system/bin pl.localagent.ai.TestAppIntent069"
