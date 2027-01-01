#!/usr/bin/env bash
# Standard installed official SDK/avdmanager route, only own fresh disposable AVD.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd);scratch=$(realpath -- "$1");sdk=$(realpath -- "$2")
export ANDROID_HOME="$sdk" ANDROID_SDK_ROOT="$sdk"
export ANDROID_USER_HOME="$scratch/android-user" ANDROID_AVD_HOME="$scratch/android-avd"
mkdir -m 700 "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
adb="$sdk/platform-tools/adb";emulator="$sdk/emulator/emulator";avd="$sdk/cmdline-tools/latest/bin/avdmanager"
pulse_lib="$scratch/emulator-deps/usr/lib/x86_64-linux-gnu";test -d "$pulse_lib" && test -d "$pulse_lib/pulseaudio"
emulator_env=(env -u LD_PRELOAD "LD_LIBRARY_PATH=$pulse_lib:$pulse_lib/pulseaudio")
unset ADB_SERVER_SOCKET ANDROID_ADB_SERVER_ADDRESS ANDROID_SERIAL || true
export ANDROID_ADB_SERVER_PORT=5038
# Stage05 known working standard avdmanager/device config; 'no' only declines custom hardware profile.
printf 'no\n' | timeout 60 "$avd" create avd --force -n boblitertqa071 -p "$ANDROID_AVD_HOME/boblitertqa071.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
test -f "$ANDROID_AVD_HOME/boblitertqa071.avd/config.ini"
grep -E '^image.sysdir.1=system-images/android-35/google_apis/x86_64/?$' "$ANDROID_AVD_HOME/boblitertqa071.avd/config.ini"
listed=$("${emulator_env[@]}" "$emulator" -list-avds);printf '%s\n' "$listed";test "$listed" = boblitertqa071
# Own only the new server port and emulator process.
test -z "$(ss -ltn | awk '$4 ~ /:5038$/')"
ep=""
cleanup_emulator(){ local rc=$?;set +e;if [[ -n "$ep" ]];then kill "$ep" 2>/dev/null || true;wait "$ep" 2>/dev/null || true;fi;"$adb" kill-server >/dev/null 2>&1 || true;if [[ "$rc" != 0 && -f "$scratch/emulator.log" ]];then tail -40 "$scratch/emulator.log";fi;return "$rc"; }
trap cleanup_emulator EXIT
"$adb" start-server;test -z "$("$adb" devices | awk 'NR>1 && NF>=2')"
test -e /dev/kvm
if [[ ! -r /dev/kvm || ! -w /dev/kvm ]];then sudo chmod a+rw /dev/kvm;fi
"${emulator_env[@]}" "$emulator" -avd boblitertqa071 -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none -memory 4096 -cores 2 > "$scratch/emulator.log" 2>&1 &
ep=$!
timeout 150 "$adb" wait-for-device
for _ in $(seq 1 90);do
 if [[ "$("$adb" shell getprop sys.boot_completed | tr -d '\r')" = 1 ]];then break;fi
 sleep 4
done
test "$("$adb" shell getprop sys.boot_completed | tr -d '\r')" = 1
"$adb" get-serialno | grep -E '^emulator-[0-9]+$'
"$adb" shell getprop ro.build.fingerprint
"$adb" shell input keyevent 82
bash "$here/native_qa.sh" "$scratch" "$sdk"
cleanup_emulator
trap - EXIT
echo 'PASS standard disposable emulator stopped; no artifacts or model weights'
