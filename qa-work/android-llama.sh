#!/usr/bin/env bash
# Synthetic evaluation only. Never put these models or this emulator runtime in the app.
set -euo pipefail
mkdir -p result
test -e /dev/kvm || { echo 'No KVM; cannot run emulator.'; exit 1; }
sudo chmod a+rw /dev/kvm
tool="$(find "$ANDROID_HOME" -type f -name sdkmanager -print -quit 2>/dev/null || true)"
if [ -z "$tool" ]; then
  curl --fail --location --retry 2 --max-time 180 'https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip' -o "$RUNNER_TEMP/cmdline-tools.zip"
  echo 'd313adb7aedccf6cf0cfca51ec180f0059f5f8f8  '"$RUNNER_TEMP/cmdline-tools.zip" | sha1sum -c -
  unzip -q "$RUNNER_TEMP/cmdline-tools.zip" -d "$RUNNER_TEMP/bob-tools"
  tool="$RUNNER_TEMP/bob-tools/cmdline-tools/bin/sdkmanager"
fi
test -x "$tool"

export PATH="$(dirname "$tool"):$PATH"


sdkmanager --sdk_root="$ANDROID_HOME" 'platform-tools' 'emulator' 'system-images;android-35;google_apis;x86_64'

ndk="$(find "$ANDROID_HOME/ndk" -maxdepth 1 -mindepth 1 -type d | sort -V | tail -1)"
test -f "$ndk/build/cmake/android.toolchain.cmake"
git init -q engine
git -C engine fetch -q --depth=1 https://github.com/ggml-org/llama.cpp.git 7b923e60af99239b876f33c192b736623ab573cf
git -C engine checkout --detach FETCH_HEAD
test "$(git -C engine rev-parse HEAD)" = 7b923e60af99239b876f33c192b736623ab573cf
cmake -S engine -B build -G Ninja -DCMAKE_TOOLCHAIN_FILE="$ndk/build/cmake/android.toolchain.cmake" \
    -DANDROID_ABI=x86_64 -DANDROID_PLATFORM=android-28 -DANDROID_STL=c++_static \
    -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_OPENMP=OFF -DGGML_AVX=OFF \
    -DGGML_AVX2=OFF -DGGML_FMA=OFF -DGGML_F16C=OFF -DGGML_BMI2=OFF -DGGML_LLAMAFILE=OFF \
    -DBUILD_SHARED_LIBS=OFF -DLLAMA_OPENSSL=OFF -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF \
    -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_SERVER=ON -DLLAMA_BUILD_TOOLS=ON -DLLAMA_BUILD_UI=OFF
cmake --build build --target llama-server -j 3 > /tmp/compile.log 2>&1 || { tail -70 /tmp/compile.log; exit 1; }
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
export ANDROID_USER_HOME="$RUNNER_TEMP/bob-android-user"
export ANDROID_AVD_HOME="$RUNNER_TEMP/bob-android-avd"
mkdir -p "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
echo 'no' | avdmanager create avd --force -n bobqa -p "$ANDROID_AVD_HOME/bobqa.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
find "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME" -maxdepth 2 -name '*.ini' -print
test -f "$ANDROID_AVD_HOME/bobqa.ini"
emulator -list-avds | grep -Fx bobqa
emulator -avd bobqa -memory 5760 -cores 3 -partition-size 6144 -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none > /tmp/emulator.log 2>&1 &
ep=$!
trap 'kill "$ep" || true; tail -100 /tmp/emulator.log > result/emulator.log || true' EXIT
timeout 150 adb wait-for-device || { tail -100 /tmp/emulator.log; exit 1; }
for i in $(seq 1 90); do if [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; then break; fi; sleep 4; done
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1

adb shell mkdir -p /data/local/tmp/bob-bin
adb push build/bin/llama-server /data/local/tmp/bob-bin/
adb shell chmod 755 /data/local/tmp/bob-bin/llama-server
adb shell cat /proc/meminfo | head -5
adb shell df -h /data
python3 qa-work/bench_models.py --extended --profiles qwen3-0.6b qwen3-1.7b qwen3-4b --android --server /data/local/tmp/bob-bin/llama-server \
    --fetch --weights weights --output result || { tail -n 25 result/*.log; exit 1; }
