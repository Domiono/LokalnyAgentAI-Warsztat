#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
app=$(realpath "${1:?pass exact disposable QA APK}")
test -f "$app"
tmp=$(mktemp -d)
remote_app=/data/local/tmp/bob-parser-candidate068.apk
remote_test=/data/local/tmp/bob-parser-smoke068.apk
trap 'adb shell rm -f "$remote_app" "$remote_test" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/dex"
AJ="$ANDROID_HOME/platforms/android-35/android.jar"
javac -source 8 -target 8 -encoding UTF-8 -cp "$AJ" -d "$tmp/classes" "$here/bob-android/TestParserInit066.java"
jar cf "$tmp/classes.jar" -C "$tmp/classes" .
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 28 --lib "$AJ" --output "$tmp/dex" "$tmp/classes.jar"
(cd "$tmp/dex" && zip "$tmp/test.apk" classes.dex)
adb push "$app" "$remote_app"
adb push "$tmp/test.apk" "$remote_test"
adb shell chmod 444 "$remote_app" "$remote_test"
mapfile -t classes < <(find "$here/bob-android/src/pl/localagent/ai" -maxdepth 1 \( -name '*066.java' -o -name '*068.java' \) -printf '%f\n' | sed 's/\.java$//' | sort)
# test reflection loads classes in the candidate APK, never recompiled sources.
adb shell "CLASSPATH=$remote_app:$remote_test app_process /system/bin pl.localagent.ai.TestParserInit066 ${classes[*]}"
