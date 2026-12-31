#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tmp=$(mktemp -d)
remote=/data/local/tmp/bob-artifact-snapshot067-test.apk
fixtures=/data/local/tmp/bob-artifact-snapshot067-fixture
trap 'adb shell rm -rf "$remote" "$fixtures" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/dex" "$tmp/fixture"
python3 "$here/bob-python/artifact_snapshot_fixture067.py" "$tmp/fixture"
AJ="$ANDROID_HOME/platforms/android-35/android.jar"
javac -source 8 -target 8 -encoding UTF-8 -cp "$AJ" -sourcepath "$here/bob-android/src" -d "$tmp/classes" "$here/bob-android/TestArtifactSnapshot067.java"
jar cf "$tmp/classes.jar" -C "$tmp/classes" .
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 28 --lib "$AJ" --output "$tmp/dex" "$tmp/classes.jar"
(cd "$tmp/dex" && zip "$tmp/test.apk" classes.dex)
adb push "$tmp/test.apk" "$remote";adb shell chmod 444 "$remote"
adb shell mkdir -p "$fixtures";adb push "$tmp/fixture/." "$fixtures"
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestArtifactSnapshot067 $fixtures"
