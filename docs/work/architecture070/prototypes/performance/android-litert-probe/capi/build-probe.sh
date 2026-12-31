#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ANDROID_HOME:?SDK required}"
NDK="$ANDROID_HOME/ndk/28.2.13676358/toolchains/llvm/prebuilt/linux-x86_64/bin"
test -x "$NDK/aarch64-linux-android28-clang"
test -x "$NDK/x86_64-linux-android28-clang"
mkdir -p build
python verify_release.py > build/vendor-proof.json
for key in arm64 x86_64; do
  case "$key" in arm64) cc=aarch64-linux-android28-clang;; x86_64) cc=x86_64-linux-android28-clang;; esac
  output="build/$key"; mkdir -p "$output"
  cp "build/vendor/lib/android_$key/liblitert-lm.so" "$output/"
  "$NDK/$cc" -std=c11 -Wall -Wextra -Werror -O2 -fPIE -pie -I build/vendor/include c_api_probe.c -L "$output" -Wl,--no-undefined -Wl,-z,relro,-z,now -Wl,-rpath,'$ORIGIN' -l:liblitert-lm.so -o "$output/c-api-probe"
  "$NDK/llvm-readelf" -h -d "$output/c-api-probe" > "$output/link-proof.txt"
  sha256sum "$output/c-api-probe" "$output/liblitert-lm.so" > "$output/sha256.txt"
done
