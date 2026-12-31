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
echo 'QA_NATIVE_BEFORE_MEMINFO'
adb shell cat /proc/meminfo | sed -n '1,15p'
echo 'QA_NATIVE_BEFORE_PIDS'
(adb shell ps -A -o PID,PPID,RSS,NAME || adb shell ps -A) | sed -n '1,45p'
set +e
timeout 45 adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestEngineCleanup070"
rc=$?
set -e
echo "QA_NATIVE_EXIT=$rc"
echo 'QA_NATIVE_AFTER_MEMINFO'
adb shell cat /proc/meminfo | sed -n '1,15p' || true
echo 'QA_NATIVE_AFTER_PIDS'
(adb shell ps -A -o PID,PPID,RSS,NAME || adb shell ps -A) | sed -n '1,45p' || true
if [ "$rc" != 0 ]; then
  echo 'QA_NATIVE_CRASH_LOG'
  adb logcat -d -b crash -t 80 || true
  echo 'QA_NATIVE_LMKD_AND_ART_LOG'
  adb logcat -d -b all -t 1200 | grep -Ei 'lmkd|lowmemorykiller|out of memory|am_kill|am_proc_died|app_process|Fatal signal|SIGKILL|tombstoned|TestEngineCleanup070' | tail -100 || true
  echo 'QA_NATIVE_EVENTS'
  adb logcat -d -b events -t 500 | grep -Ei 'am_kill|am_proc_died|am_low_memory|lmk' | tail -80 || true
  echo 'QA_NATIVE_KERNEL_IF_PERMITTED'
  adb shell dmesg 2>&1 | grep -Ei 'oom|kill|denied|permitted' | tail -40 || true
fi
exit "$rc"
