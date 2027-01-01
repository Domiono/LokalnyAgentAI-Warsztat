#!/usr/bin/env bash
# One fixed standard-runner mode; outer workflow enforces parent/ref/manifest before any network.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd)
scratch=$(realpath -- "$1")
mode=$2
[[ "$mode" == arm64 || "$mode" == emulator-x64 ]]
[[ -d "$scratch" && ! -L "$scratch" ]]
bash "$here/source_fetch_cpu.sh" "$scratch"
curl --fail --location --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 738633529  'https://dl.google.com/android/repository/android-ndk-r30-linux.zip' -o "$scratch/ndk-r30.zip"
bash "$here/build_cpu.sh" "$scratch" "$scratch/ndk-r30.zip" "$mode"
if [[ "$mode" == emulator-x64 ]]; then
 # Preserve exact independently verified worker while freeing NDK/source/build space before official SDK downloads.
 test -n "${ANDROID_HOME:-}" && test -n "${JAVA_HOME_21_X64:-}"
 runner_sdk=$(realpath -- "$ANDROID_HOME")
 export JAVA_HOME="$JAVA_HOME_21_X64"
 export PATH="$JAVA_HOME/bin:/usr/local/bin:/usr/bin:/bin"
 java -version;sha256sum "$(realpath "$JAVA_HOME/bin/javac")" "$(realpath "$JAVA_HOME/bin/keytool")"
 worker="$scratch/build-cpu/bob-sd-worker"
 expected=$(sha256sum "$worker"|cut -d' ' -f1)
 mv -- "$worker" "$scratch/worker.saved"
 for p in "$scratch/upstream" "$scratch/ndk" "$scratch/build-cpu"; do
   test -d "$p" && test ! -L "$p"
   rm -rf --one-file-system -- "$p"
 done
 rm -- "$scratch/ndk-r30.zip"
 mkdir -m 700 "$scratch/build-cpu"
 mv -- "$scratch/worker.saved" "$worker"
 test "$(sha256sum "$worker"|cut -d' ' -f1)" = "$expected"
 python3 "$here/verify_elf.py" "$worker" emulator-x64
 df -h "$scratch"
 python3 "$here/provision_sdk.py" "$scratch"
 bash "$here/boot_emulator.sh" "$scratch" "$runner_sdk"
 echo 'PASS native x86_64 API35 negative no-weight QA, no generation'
else
 echo 'PASS ARM64 API28 full inference worker link only, no execution'
fi
