#!/usr/bin/env bash
# The x86_64 engine only exists in a disposable QA workspace. No APK, log or model is exported.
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
test -d "$ANDROID_HOME/platforms/android-35" || sdkmanager --sdk_root="$ANDROID_HOME" 'platforms;android-35'
test -d "$ANDROID_HOME/build-tools/36.0.0" || sdkmanager --sdk_root="$ANDROID_HOME" 'build-tools;36.0.0'
python3 qa-work/engine_desktop.py --fetch-only
mkdir -p engine-qa
cp build/bin/llama-server engine-qa/libagent_server.so
cd bob-android
# Only the disposable test manifest is debuggable for app-private seed data.
sed -i 's/<application android:label/<application android:debuggable="true" android:label/' AndroidManifest.xml
sed -i 's|arm64-v8a|x86_64|g' build-unsigned.sh
# Test-only observer. Store only an integer when tokenization succeeds.
test "$(grep -c 'return result.length();' src/pl/localagent/ai/ContextWindow059.java)" = 1
sed -i 's|return result.length();|android.util.Log.i("BobTokenQA",Integer.toString(result.length())); return result.length();|' src/pl/localagent/ai/ContextWindow059.java
python3 -B ../qa-work/writer_probe059.py --instrument-qa-copy
bash build-unsigned.sh ../engine-qa
ephemeral=$(openssl rand -hex 18)
keytool -genkeypair -alias qa -keyalg RSA -keysize 2048 -validity 10 -dname 'CN=QA only' -keystore /tmp/ephemeral-qa.p12 -storetype PKCS12 -storepass "$ephemeral" -keypass "$ephemeral" >/dev/null 2>&1
"$ANDROID_HOME/build-tools/36.0.0/apksigner" sign --ks /tmp/ephemeral-qa.p12 --ks-pass pass:"$ephemeral" --ks-key-alias qa --out /tmp/QA-ONLY.apk Bob-AI-unsigned.apk
rm -f /tmp/ephemeral-qa.p12
cd ..
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
export ANDROID_USER_HOME="$RUNNER_TEMP/bob-android-user"
export ANDROID_AVD_HOME="$RUNNER_TEMP/bob-android-avd"
mkdir -p "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"
echo 'no' | avdmanager create avd --force -n bobqa -p "$ANDROID_AVD_HOME/bobqa.avd" -k 'system-images;android-35;google_apis;x86_64' -d pixel_2
find "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME" -maxdepth 2 -name '*.ini' -print
test -f "$ANDROID_AVD_HOME/bobqa.ini"
emulator -list-avds | grep -Fx bobqa
# RAM means free memory in the user-facing budget. Test both sides of the actual guard.
for mode in limited normal; do
  if [[ "$mode" == limited ]]; then memory=3712; else memory=6144; fi
  export BOB_TRIAL_MODE="$mode"
emulator -avd bobqa -wipe-data -memory "$memory" -cores 3 -partition-size 6144 -no-audio -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -camera-back none -camera-front none > /tmp/emulator.log 2>&1 &
ep=$!
trap 'kill "$ep" || true; tail -100 /tmp/emulator.log > result/emulator.log || true' EXIT
timeout 150 adb wait-for-device || { tail -100 /tmp/emulator.log; exit 1; }
for i in $(seq 1 90); do if [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; then break; fi; sleep 4; done
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1


adb shell input keyevent 82
sleep 12
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0
adb install /tmp/QA-ONLY.apk
adb shell df -h /data
python3 qa-work/engine_android.py
adb emu kill
wait "$ep" || true
trap - EXIT
done
