#!/usr/bin/env bash
set -euo pipefail
p="$(cd "$(dirname "$0")" && pwd)"; base="$(dirname "$p")"
: "${ANDROID_HOME:?SDK path required}"
: "${BOB_GEOMETRY_QA_DIR:?disposable build path required}"
out="$BOB_GEOMETRY_QA_DIR"; mkdir -p "$out"/{classes,dex,assets}
tool="$ANDROID_HOME/build-tools/36.0.0"; jar="$ANDROID_HOME/platforms/android-35/android.jar"
(cd "$base/geometry-mobile"; sha256sum -c MANIFEST.sha256; python3 build_worker070.py; python3 build_shell070.py; python3 build_java_kernel070.py)
(cd "$base/geometry-native"; sha256sum -c MANIFEST.sha256)
(cd "$base/geometry-native-diagnostic"; sha256sum -c MANIFEST.sha256; python3 prepare.py)
python3 "$p/prepare.py"
cp "$p/generated/"{shell.html,geometry-worker.mjs} "$out/assets/"
cp "$base/geometry/package/LICENSE" "$out/assets/manifold-LICENSE.txt"
cp "$base/geometry-native/"{ring,cup,joined}-{before,after}.json "$out/assets/"
(cd "$out/assets"; sha256sum shell.html geometry-worker.mjs manifold-LICENSE.txt *.json)
javac -source 8 -target 8 -encoding UTF-8 -bootclasspath "$jar" -d "$out/classes" "$p/generated/GeometrySmoke070.java" "$p/generated/OfflineGeometryHost070.java" "$base/geometry-native/GeometrySmokeActivity070.java" "$base/geometry-mobile/"{GeometryReceiptBridge070,TestGeometryReceiptBridge070}.java "$base/geometry-mobile/scratch/GeometryHost070.java"
find "$out/classes" -name '*.class' -print > "$out/classes.list"
"$tool/d8" --min-api 26 --lib "$jar" --output "$out/dex" @"$out/classes.list"
"$tool/aapt2" link -I "$jar" --manifest "$base/geometry-native/AndroidManifest.xml" -A "$out/assets" -o "$out/resources.apk"
cp "$out/resources.apk" "$out/unsigned.apk"
(cd "$out/dex"; zip -q "$out/unsigned.apk" classes.dex)
"$tool/zipalign" -f 4 "$out/unsigned.apk" "$out/aligned.apk"
sha256sum "$out/aligned.apk" "$out/dex/classes.dex"
