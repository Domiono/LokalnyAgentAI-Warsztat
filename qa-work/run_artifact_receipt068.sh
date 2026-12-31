#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tmp=$(mktemp -d);remote=/data/local/tmp/bob-receipt068-qa.apk; data=/data/local/tmp/bob-receipt068-fixture
trap 'adb shell rm -rf "$remote" "$data" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/dex"
AJ="$ANDROID_HOME/platforms/android-35/android.jar"
j="${JSOUP_JAR:-$here/bob-android/vendor/jsoup-1.24.1.jar}"
if [[ ! -f "$j" ]]; then
 j="$tmp/jsoup-1.24.1.jar"
 curl --fail --location --retry 2 --max-time 60 https://repo.maven.apache.org/maven2/org/jsoup/jsoup/1.24.1/jsoup-1.24.1.jar -o "$j"
fi
echo 'fabbb4aaf7fb5340aed0613826ecd110427999d765d8e0367cedde2950d7097c  '"$j" | sha256sum -c
javac -source 8 -target 8 -encoding UTF-8 -cp "$AJ:$j" -sourcepath "$here/bob-android/src" -d "$tmp/classes" "$here/bob-android/TestArtifactReceipt068.java"
jar cf "$tmp/classes.jar" -C "$tmp/classes" .
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 28 --lib "$AJ" --output "$tmp/dex" "$tmp/classes.jar" "$j"
(cd "$tmp/dex" && zip "$tmp/test.apk" classes*.dex)
adb push "$tmp/test.apk" "$remote";adb shell chmod 444 "$remote"
for case in after missing mismatch source-changed; do
 adb shell rm -rf "$data"
 start=before; if [[ "$case" == after || "$case" == source-changed ]]; then start=after; fi
 adb logcat -c
 set +e
 adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestArtifactReceipt068 crash-$start $data" 2>&1 | tee "$tmp/crash-$case.txt"
 rc=${PIPESTATUS[0]}
 set -e
 echo "expected exit case=$case rc=$rc"
 # Only a proven intended exit is accepted. A signal without the marker
 # above the call to System.exit is not an expected interruption.
 if [[ ( "$rc" != 73 && "$rc" != 137 ) ]] || ! tr -d '\r' < "$tmp/crash-$case.txt" | grep -Fxq "NATIVE RECEIPT MARKED WRITING; ABRUPT EXIT crash-$start"; then
   adb logcat -d -b crash -b main -b system | tail -250 || true
   exit 1
 fi
 set +e
 adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestArtifactReceipt068 recover-$case $data" 2>&1 | tee "$tmp/recover-$case.txt"
 rc=${PIPESTATUS[0]}
 set -e
 if [[ "$rc" != 0 ]] || ! grep -Fq "PASS native recover-$case:" "$tmp/recover-$case.txt"; then
   adb logcat -d -b crash -b main -b system | tail -250 || true
   exit 1
 fi
done
