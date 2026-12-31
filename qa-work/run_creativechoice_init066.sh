#!/usr/bin/env bash
# Real Android ICU class initialization/parity test on disposable emulator.
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tmp=$(mktemp -d)
remote=/data/local/tmp/bob-creativechoice066-test.apk
trap 'adb shell rm -f "$remote" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/dex"
aj="$ANDROID_HOME/platforms/android-35/android.jar"
j="${JSOUP_JAR:-$ANDROID_HOME/jsoup-1.24.1.jar}"
if [[ ! -f "$j" ]]; then
    j="$tmp/jsoup-1.24.1.jar"
    curl --fail --location --retry 2 --max-time 60 https://repo.maven.apache.org/maven2/org/jsoup/jsoup/1.24.1/jsoup-1.24.1.jar -o "$j"
fi
echo 'fabbb4aaf7fb5340aed0613826ecd110427999d765d8e0367cedde2950d7097c  '"$j" | sha256sum -c
# Use actual current sources, not a copied parser.
javac -source 8 -target 8 -encoding UTF-8 -cp "$aj:$j" -sourcepath "$here/bob-android/src" -d "$tmp/classes" "$here/bob-android/TestCreativeChoiceInit066.java"
jar cf "$tmp/classes.jar" -C "$tmp/classes" .
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 28 --lib "$aj" --output "$tmp/dex" "$tmp/classes.jar" "$j"
(cd "$tmp/dex" && zip "$tmp/test.apk" classes*.dex)
adb push "$tmp/test.apk" "$remote"
adb shell chmod 444 "$remote"
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestCreativeChoiceInit066"
