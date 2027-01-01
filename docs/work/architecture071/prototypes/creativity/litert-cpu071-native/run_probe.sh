#!/usr/bin/env bash
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd);scratch=$(realpath -- "$1")
[[ -d "$scratch" && ! -L "$scratch" && -n "${ANDROID_HOME:-}" && -n "${JAVA_HOME_21_X64:-}" ]]
export JAVA_HOME="$JAVA_HOME_21_X64"
export PATH="$JAVA_HOME/bin:/usr/local/bin:/usr/bin:/bin"
sdk=$(realpath -- "$ANDROID_HOME")
java -version;sha256sum "$(realpath "$JAVA_HOME/bin/javac")" "$(realpath "$JAVA_HOME/bin/keytool")"
# Check the actual known-working standard SDK route first. If unavailable, stop explicitly; no blind alternative downloads.
bash "$here/prepare_standard_sdk.sh" "$sdk" "$scratch"
bash "$here/build_native.sh" "$scratch"
# Exact completed crosslinks and model/runtime retained; remove large NDK owned scratch before emulator boot.
test -d "$scratch/ndk" && test ! -L "$scratch/ndk";rm -rf --one-file-system -- "$scratch/ndk";rm -- "$scratch/ndk-r30.zip"
bash "$here/boot_standard.sh" "$scratch" "$sdk"
