#!/usr/bin/env bash
# Exact verified official SDK packages provisioned only in unique scratch.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd)
scratch=$(realpath -- "$1")
runner_sdk=$(realpath -- "$2")
sdk="$scratch/sdk"
[[ -d "$sdk" && "$sdk" != "$runner_sdk" && -x "$runner_sdk/cmdline-tools/latest/bin/avdmanager" ]]
avdmanager="$runner_sdk/cmdline-tools/latest/bin/avdmanager"
# Existing standard runner Java and command-line package used only for AVD config.
sha256sum "$avdmanager"
cat "$runner_sdk/cmdline-tools/latest/source.properties"
export ANDROID_HOME="$sdk" ANDROID_SDK_ROOT="$sdk"
export ANDROID_USER_HOME="$scratch/android-user" ANDROID_AVD_HOME="$scratch/android-avd"
mkdir -m 700 "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
export HOME="$ANDROID_USER_HOME"
adb="$sdk/platform-tools/adb";emulator="$sdk/emulator/emulator"
test -x "$adb" && test -x "$emulator"
python3 "$here/provision_emulator_deps.py" "$scratch" "$sdk"
pulse_lib="$scratch/emulator-deps/usr/lib/x86_64-linux-gnu"
emulator_env=(env "LD_LIBRARY_PATH=$pulse_lib:$pulse_lib/pulseaudio")
"$adb" version; "${emulator_env[@]}" "$emulator" -version
sha256sum "$adb" "$emulator"
# No physical device and no unrelated ADB server; unique server port and AVD.
unset ADB_SERVER_SOCKET ANDROID_ADB_SERVER_ADDRESS ANDROID_SERIAL || true
export ANDROID_ADB_SERVER_PORT=5038
# Establish owned server only if unique loopback port not already listening.
test -z "$(ss -ltn | awk '$4 ~ /:5038$/')"
ep=""
cleanup_emulator(){
    if [[ -n "$ep" ]];then
      kill "$ep" 2>/dev/null || true
      wait "$ep" 2>/dev/null || true
    fi
    "$adb" kill-server >/dev/null 2>&1 || true
}
trap cleanup_emulator EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
"$adb" start-server
test -z "$("$adb" devices | awk 'NR>1 && NF>=2')"
test -e /dev/kvm
if [[ ! -r /dev/kvm || ! -w /dev/kvm ]];then sudo chmod a+rw /dev/kvm;fi
printf 'no\n' | timeout 60 "$avdmanager" create avd --force -n bobdiffusionqa071 -p "$ANDROID_AVD_HOME/bobdiffusionqa071.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
test -f "$ANDROID_AVD_HOME/bobdiffusionqa071.avd/config.ini"
grep -E '^image.sysdir.1=system-images/android-35/google_apis/x86_64/?$' "$ANDROID_AVD_HOME/bobdiffusionqa071.avd/config.ini"
"${emulator_env[@]}" "$emulator" -avd bobdiffusionqa071 -sysdir "$sdk/system-images/android-35/google_apis/x86_64" -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none -memory 4096 -cores 2 > "$scratch/emulator.log" 2>&1 &
ep=$!
timeout 150 "$adb" wait-for-device
for _ in $(seq 1 90);do
 if [[ "$("$adb" shell getprop sys.boot_completed | tr -d '\r')" = 1 ]];then break;fi
 sleep 4
done
test "$("$adb" shell getprop sys.boot_completed | tr -d '\r')" = 1
"$adb" get-serialno | grep -E '^emulator-[0-9]+$'
"$adb" shell getprop ro.build.fingerprint
# Unlock fresh disposable emulator only; no physical user device.
"$adb" shell input keyevent 82
bash "$here/native_qa.sh.proposal" "$scratch" "$sdk" "$scratch/build-cpu/bob-sd-worker"
cleanup_emulator
trap - EXIT INT TERM
echo 'PASS disposable emulator stopped and private SDK/AVD awaits scoped outer cleanup'
