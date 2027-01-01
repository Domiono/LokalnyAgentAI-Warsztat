#!/usr/bin/env bash
# No NDK, runtime, model, or user data. Standard pinned SDK/closure previously actually reached boot/install.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd);scratch=$(realpath -- "$1")
[[ -d "$scratch" && ! -L "$scratch" && -n "${ANDROID_HOME:-}" && -n "${JAVA_HOME_21_X64:-}" ]]
export JAVA_HOME="$JAVA_HOME_21_X64"
export PATH="$JAVA_HOME/bin:/usr/local/bin:/usr/bin:/bin"
sdk=$(realpath -- "$ANDROID_HOME")
java -version;sha256sum "$(realpath "$JAVA_HOME/bin/javac")" "$(realpath "$JAVA_HOME/bin/keytool")"
bash "$here/prepare_standard_sdk.sh" "$sdk" "$scratch"
bash "$here/boot_standard.sh" "$scratch" "$sdk"
