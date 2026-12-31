#!/usr/bin/env bash
# REVIEW ONLY; no CI trigger. Run solely on a fresh isolated disposable emulator after root approves.
set -euo pipefail
[[ "${BOB070_ISOLATED_EMULATOR_APPROVED:-}" == YES ]] || { echo HOLD; exit 1; }
d="$(cd "$(dirname "$0")" && pwd)"
: "${ANDROID_HOME:?}" "${BOB070_MODEL_FILE:?}" "${BOB070_VECTOR_FILE:?}" "${BOB070_AAR_FILE:?}" "${BOB070_SERIAL:?}"
a="$ANDROID_HOME/build-tools/35.0.0"; sdk="$ANDROID_HOME/platforms/android-35/android.jar"; adb=("$ANDROID_HOME/platform-tools/adb" -s "$BOB070_SERIAL")
[[ "$BOB070_SERIAL" == emulator-* ]]
[[ "$("${adb[@]}" shell getprop ro.kernel.qemu | tr -d '\r')" == 1 ]]
# Unlike production package, unique disposable synthetic application.
pkg=bob.qa.semantic070
[[ -z "$("${adb[@]}" shell pm list packages "$pkg" | tr -d '\r')" ]]
check(){ printf '%s  %s\n' "$1" "$2" | sha256sum -c -; }
check 04a4617a9c797cf49225595e45b5546081cb34c86ac817581141577d3b7dbfe2 "$BOB070_AAR_FILE"
check 98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f "$BOB070_MODEL_FILE"
check 38ca2353041c551f577f370fb02b410931204c69698823d98c38704ee65e2be2 "$BOB070_VECTOR_FILE"
check 9acc3912b8b80280ec5c46b40f939deaadfb22d562cd1ba161dfdf554498850a "$d/host-reference.json"
tmp="$(mktemp -d)"; installed=0
cleanup(){ if [[ $installed == 1 ]]; then "${adb[@]}" shell am force-stop "$pkg" || true; "${adb[@]}" uninstall "$pkg" || true; fi; rm -rf "$tmp"; }
trap cleanup EXIT
mkdir "$tmp/aar" "$tmp/classes" "$tmp/dex" "$tmp/lib"
unzip -q "$BOB070_AAR_FILE" classes.jar 'jni/arm64-v8a/*' 'jni/x86_64/*' -d "$tmp/aar"
for abi in arm64-v8a x86_64; do mkdir "$tmp/lib/$abi"; cp "$tmp/aar/jni/$abi/"*.so "$tmp/lib/$abi/"; done
javac -encoding UTF-8 -source 8 -target 8 -cp "$sdk:$tmp/aar/classes.jar" -d "$tmp/classes" "$d/RuntimeProbe070.java"
"$a/d8" --min-api 24 --lib "$sdk" --output "$tmp/dex" "$tmp/aar/classes.jar" "$tmp/classes/bob/qa/semantic070/RuntimeProbe070.class"
"$a/aapt2" link -I "$sdk" --manifest "$d/AndroidManifest.xml" -o "$tmp/unsigned.apk"
(cd "$tmp/dex" && zip -q "$tmp/unsigned.apk" classes*.dex)
(cd "$tmp" && zip -q -0 -r "$tmp/unsigned.apk" lib)
"$a/zipalign" -P 16 -f 4 "$tmp/unsigned.apk" "$tmp/aligned.apk"
keytool -genkeypair -keystore "$tmp/ephemeral.jks" -storepass qaonly123 -keypass qaonly123 -alias qa -keyalg RSA -keysize 2048 -validity 1 -dname CN=SyntheticQA
"$a/apksigner" sign --ks "$tmp/ephemeral.jks" --ks-pass pass:qaonly123 --key-pass pass:qaonly123 --out "$tmp/probe.apk" "$tmp/aligned.apk"
"$a/apksigner" verify "$tmp/probe.apk"
"$a/zipalign" -c -P 16 4 "$tmp/probe.apk"
"${adb[@]}" install "$tmp/probe.apk"; installed=1
# Only explicitly precomputed synthetic inputs, no app/user data and no Internet permission.
"${adb[@]}" shell run-as "$pkg" mkdir -p files
"${adb[@]}" shell -T "run-as $pkg sh -c 'cat >files/model.onnx'" < "$BOB070_MODEL_FILE"
"${adb[@]}" shell -T "run-as $pkg sh -c 'cat >files/vectors.json'" < "$BOB070_VECTOR_FILE"
"${adb[@]}" shell -T "run-as $pkg sh -c 'cat >files/reference.json'" < "$d/host-reference.json"
timeout 150 "${adb[@]}" shell am instrument -w "$pkg/.RuntimeProbe070" | tee "$d/native-runtime.log"
grep -q '^INSTRUMENTATION_RESULT: status=PASS_RUNTIME_ONLY_NO_TOKENIZER' "$d/native-runtime.log"
grep -q '^INSTRUMENTATION_CODE: -1' "$d/native-runtime.log"
"${adb[@]}" shell am force-stop "$pkg"
[[ -z "$("${adb[@]}" shell pidof "$pkg" | tr -d '\r')" ]]
# Retain only synthetic textual result; never copy APK, private app data or runtime binaries to artifacts.
