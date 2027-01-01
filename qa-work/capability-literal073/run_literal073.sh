#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
app=$(realpath "${1:?pass exact disposable QA APK}")
tmp=$(mktemp -d)
remote_app=/data/local/tmp/bob-literal073.apk
remote_test=/data/local/tmp/bob-literal073-test.apk
remote_cases=/data/local/tmp/bob-literal073-cases.json
trap 'adb shell rm -f "$remote_app" "$remote_test" "$remote_cases" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
mkdir -p "$tmp/classes" "$tmp/dex"
AJ="$ANDROID_HOME/platforms/android-35/android.jar"
javac -source 8 -target 8 -encoding UTF-8 -cp "$AJ" -sourcepath "$here/bob-android/src" -d "$tmp/classes" "$here/qa-work/TestCapabilityLiteral073.java" "$here/qa-work/TestLiteralAmbiguity073.java"
# Only QA harness classes are included; provider resolves from actual Bob APK.
jar cf "$tmp/test.jar" -C "$tmp/classes" pl/localagent/ai/TestCapabilityLiteral073.class -C "$tmp/classes" pl/localagent/ai/TestLiteralAmbiguity073.class
"$ANDROID_HOME/build-tools/36.0.0/d8" --min-api 28 --lib "$AJ" --output "$tmp/dex" "$tmp/test.jar"
(cd "$tmp/dex" && zip "$tmp/test.apk" classes.dex)
adb push "$app" "$remote_app"
adb push "$tmp/test.apk" "$remote_test"
adb push "$here/qa-work/locked_literal073.json" "$remote_cases"
adb shell chmod 444 "$remote_app" "$remote_test" "$remote_cases"
raw=$(adb shell "CLASSPATH=$remote_app:$remote_test app_process /system/bin pl.localagent.ai.TestCapabilityLiteral073 $remote_cases strict")
printf '%s\n' "$raw"
python3 - "$raw" <<'PY'
import json,sys
x=json.loads(sys.argv[1]);assert x['total']==x['pass']==18
assert any(r['id']=='user' and r['actual']=='create' and r['pass'] for r in x['rows'])
PY
adb shell "CLASSPATH=$remote_app:$remote_test app_process /system/bin pl.localagent.ai.TestLiteralAmbiguity073"
