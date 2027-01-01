#!/usr/bin/env bash
# Standard hosted runner SDK install path known from stage05 actual native UI; fixed packages only.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd)
sdk=$(realpath -- "$1");scratch=$(realpath -- "$2")
[[ -d "$sdk" && -n "${ANDROID_HOME:-}" && "$sdk" = "$(realpath -- "$ANDROID_HOME")" ]]
tool="$sdk/cmdline-tools/latest/bin/sdkmanager";avd="$sdk/cmdline-tools/latest/bin/avdmanager"
test -x "$tool" && test -x "$avd"
sha256sum "$tool" "$avd";cat "$sdk/cmdline-tools/latest/source.properties"
missing=()
[[ -d "$sdk/platforms/android-35" ]] || missing+=('platforms;android-35')
[[ -d "$sdk/build-tools/36.0.0" ]] || missing+=('build-tools;36.0.0')
[[ -d "$sdk/platform-tools" ]] || missing+=('platform-tools')
[[ -d "$sdk/emulator" ]] || missing+=('emulator')
[[ -f "$sdk/system-images/android-35/google_apis/x86_64/package.xml" ]] || missing+=('system-images;android-35;google_apis;x86_64')
if (( ${#missing[@]} ));then
 # Use existing runner SDK licenses only. Never accept terms/answer prompts, no update or broad install.
 if ! timeout 600 "$tool" --sdk_root="$sdk" --install "${missing[@]}" </dev/null;then
  echo 'HOLD standard runner fixed SDK package unavailable or unaccepted license; no alternate install';exit 1
 fi
fi
python3 "$here/verify_standard_sdk.py" "$sdk"
python3 "$here/provision_emulator_deps.py" "$scratch" "$sdk"
pulse_lib="$scratch/emulator-deps/usr/lib/x86_64-linux-gnu"
version=$(env -u LD_PRELOAD "LD_LIBRARY_PATH=$pulse_lib:$pulse_lib/pulseaudio" "$sdk/emulator/emulator" -version 2>&1) || { printf '%s\n' "$version";echo 'HOLD exact standard emulator version/loader unavailable';exit 1; }
printf '%s\n' "$version";grep -F 'Android emulator version 37.3.10.0 (build_id 16970787)' <<<"$version"
echo 'PASS standard runner pinned official SDK/image/loader preflight; actual AVD/native boot pending'
