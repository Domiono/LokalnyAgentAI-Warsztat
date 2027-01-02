#!/usr/bin/env bash
set -euo pipefail
# Exact static matrix tuple; environment values never evaluated as shell.
case "${BOB_MATRIX_ID:?}|${BOB_CASES:?}|${BOB_INJECTS:?}|${BOB_RUNTIME:?}" in
  'local-goals|goal_flow068 goal_repair_follow068 wav_trim_follow068 goal_report068|none|goal') ;;
  'legacy-local-read|legacy_read_compat069|none|none') ;;
  'local-creative|presetlocal066 modelmaterial067 scenegoal068 radialgoal068 local_chair_save068 parametricrevision069 glbfitdims069|none|creative') ;;
  'local-programming|task_status067 copytests067 codinggoal068 javagraph069 godotstart069|none|coding') ;;
  'legacy-web|web_capability066|inject_webcapability066.py|none') ;;
  'legacy-workshop|workshop_generator066|inject_workshop_generator066.py|none') ;;
  'public-research|goal_public068|inject_goal_public068.py|none') ;;
  'research-report|research_report068|inject_research_report068.py|none') ;;
  'local-memory069|file_choice_memory069 branch_transfer069 goal_selective_recheck069|none|memory') ;;
  'web-recovery069|research_recovery_body069|inject_research_recovery_body069.py|none') ;;
  'review-revision069|reviewrevision069|none|none') ;;
  'web-twoquestions069|research_twoquestions069|inject_research_twoquestions069.py|none') ;;
  'native-apps069|app_intent069 native_compose_intent069|none|apps') ;;
  'browser-scope072|browser_scope072|none|none') ;;
  'browser-pin-memory072|browser_pin072|none|none') ;;
  'own-name072|own_name072|none|none') ;;
  'context072|required_context072|inject_required_context072.py|none') ;;
  'model-import072|model_import072|none|none') ;;
  'model-setup072|model_setup072|none|none') ;;
  'combined-continuity073|combined073|none|none') ;;
  'web-dialog073|dialog073|none|none') ;;
  'certainty074|certainty074|none|none') ;;
  'owner074|owner074|none|none') ;;
  'details074|details074|none|none') ;;
  'model-label074|model-label074|none|none') ;;
  'model-stop074|model-stop074|none|none') ;;
  'health074|health074|none|none') ;;
  'arithmetic074|arithmetic074|none|none') ;;
  'aspect074|aspect074|none|none') ;;
  'context-handoff075|context-handoff075|none|none') ;;
  'unmet-choice075|unmet-choice075|none|none') ;;
  'dated-table075|dated-table075|none|none') ;;
  'spatialworkshop075|spatialworkshop075|none|none') ;;
  'research-combined076|research-combined076|none|none') ;;
  'table-identity076|table-identity076|none|none') ;;
  'sample077-document|sample077-document|none|none') ;;
  'sample077-collection|sample077-collection|none|none') ;;
  'sample077-numeric|sample077-numeric|none|none') ;;
  'lateral077|lateral077|none|none') ;;
  'independent-anchor078|independent-anchor078|none|none') ;;
  'claim-copy078|claim-copy078|none|none') ;;
  *) printf 'HOLD unexpected exact QA matrix tuple\n' >&2; exit 1 ;;
esac
test -n "${JAVA_HOME_21_X64:-}"
export JAVA_HOME="$JAVA_HOME_21_X64";export PATH="$JAVA_HOME/bin:$PATH"
printf 'Synthetic QA injector: %s\n' "$BOB_INJECTS" | tee result/qa-injections.txt
for fixture in $BOB_INJECTS; do if [[ "$fixture" != "none" ]]; then sha256sum "qa-work/$fixture" | tee -a result/qa-injections.txt; BOB_TEST_ONLY=1 python3 "qa-work/$fixture" --test-only; fi; done
# Isolated new browser fixtures; never install their lower transport in other groups.
if [[ "${BOB_MATRIX_ID}" = browser-scope072 || "${BOB_MATRIX_ID}" = browser-pin-memory072 ]]; then
  export BOB_DISPOSABLE_HISTORY=1
  qa_json="$RUNNER_TEMP/json-20240303.jar"
  curl --fail --location --proto '=https' --max-time 60 https://repo.maven.apache.org/maven2/org/json/json/20240303/json-20240303.jar -o "$qa_json"
  echo "3cf6cd6892e32e2b4c1c39e0f52f5248a2f5b37646fdfbb79a66b46b618414ed  $qa_json" | sha256sum -c -
  common="$ANDROID_HOME/platforms/android-35/android.jar:$PWD/bob-android/vendor/jsoup-1.24.1.jar"
  mkdir -p "$RUNNER_TEMP/final-browser-classes" "$RUNNER_TEMP/final-browser-probe" result/native-runtime
  find bob-android/src -name '*.java' -print > "$RUNNER_TEMP/final-browser-sources.txt"
  javac -source 8 -target 8 -encoding UTF-8 -cp "$common" -d "$RUNNER_TEMP/final-browser-classes" @"$RUNNER_TEMP/final-browser-sources.txt" 2>&1 | tee result/final-browser-compile.log
  cp="$qa_json:$RUNNER_TEMP/final-browser-classes:$common"
  if [[ "${BOB_MATRIX_ID}" = browser-scope072 ]]; then
    sha256sum bob-android/src/pl/localagent/ai/{PublicSearchTransport071,PublicWeb}.java | tee -a result/qa-injections.txt
    python3 qa-work/revision071/inject_revision_ui071.py "$PWD"
    sha256sum bob-android/src/pl/localagent/ai/{PublicSearchTransport071,PublicWeb}.java | tee -a result/qa-injections.txt
    javac -source 8 -target 8 -encoding UTF-8 -cp "$cp" -d "$RUNNER_TEMP/final-browser-probe" bob-android/src/pl/localagent/ai/{PublicSearchTransport071,PublicWeb}.java qa-work/browser-scope072/BrowserScopeProbe072.java
    python3 qa-work/revision071/ui_revision_fixture071.py "$PWD/result/native-runtime/scope072-jvm-trace.txt" > result/scope072-jvm-server.log 2>&1 &
    sp=$!; trap 'kill "$sp" || true' EXIT
    for i in $(seq 1 50);do if grep -q '^READY' result/scope072-jvm-server.log;then break;fi;sleep .1;done
    grep -q '^READY' result/scope072-jvm-server.log
    java -cp "$RUNNER_TEMP/final-browser-probe:$cp" pl.localagent.ai.BrowserScopeProbe072 | tee result/native-runtime/scope072-jvm.txt
    python3 - <<'PYSCOPE'
import json,pathlib
assert [json.loads(x) for x in pathlib.Path('result/native-runtime/scope072-jvm-trace.txt').read_text().splitlines()]==[['talver.example.org','/manual']]*2
PYSCOPE
    kill "$sp";wait "$sp" || true;trap - EXIT
  else
    javac -source 8 -target 8 -encoding UTF-8 -cp "$cp" -d "$RUNNER_TEMP/final-browser-probe" qa-work/browser-pin072/BrowserPinRemovalProbe072.java
    java -cp "$RUNNER_TEMP/final-browser-probe:$cp" pl.localagent.ai.BrowserPinRemovalProbe072 | tee result/native-runtime/pin072-jvm.txt
    grep -q '^PASS JVM actual loopback expired signed pin listed but not selectable' result/native-runtime/pin072-jvm.txt
    sha256sum bob-android/src/pl/localagent/ai/{MainActivity,PublicSearchTransport071,PublicWeb,NativeBrowserReview070,BrowserReviewUi071}.java | tee -a result/qa-injections.txt
    python3 qa-work/browser-pin072/inject_pin_ui072.py "$PWD"
    sha256sum bob-android/src/pl/localagent/ai/{MainActivity,PublicSearchTransport071,PublicWeb,NativeBrowserReview070,BrowserReviewUi071,PinExpiryFixture072}.java | tee -a result/qa-injections.txt
  fi
fi
# Model lifecycle uses two separately verified synthetic normal-child injectors.
# Never combine with each other, browser or context transport.
if [[ "${BOB_MATRIX_ID}" = model-import072 || "${BOB_MATRIX_ID}" = model-setup072 ]]; then
  export BOB_DISPOSABLE_HISTORY=1
  common="$ANDROID_HOME/platforms/android-35/android.jar:$PWD/bob-android/vendor/jsoup-1.24.1.jar"
  mkdir -p "$RUNNER_TEMP/model-lifecycle-classes" "$RUNNER_TEMP/model-lifecycle-probe" result/native-runtime
  find bob-android/src -name '*.java' -print > "$RUNNER_TEMP/model-lifecycle-sources.txt"
  javac -source 8 -target 8 -encoding UTF-8 -cp "$common" -d "$RUNNER_TEMP/model-lifecycle-classes" @"$RUNNER_TEMP/model-lifecycle-sources.txt" 2>&1 | tee result/model-lifecycle-compile.log
  cp="$RUNNER_TEMP/model-lifecycle-classes:$common"
  sha256sum bob-android/src/pl/localagent/ai/MainActivity.java | tee -a result/qa-injections.txt
  if [[ "${BOB_MATRIX_ID}" = model-import072 ]]; then
    qa_json="$RUNNER_TEMP/json-20240303.jar"
    curl --fail --location --proto '=https' --max-time 60 https://repo.maven.apache.org/maven2/org/json/json/20240303/json-20240303.jar -o "$qa_json"
    echo "3cf6cd6892e32e2b4c1c39e0f52f5248a2f5b37646fdfbb79a66b46b618414ed  $qa_json" | sha256sum -c -
    cp="$qa_json:$cp"
    javac -source 8 -target 8 -encoding UTF-8 -cp "$cp" -d "$RUNNER_TEMP/model-lifecycle-probe" qa-work/model-import072/TestSafeModelImport072.java qa-work/model-import072/TestImportedSelection072.java
    java -Xmx128m -cp "$RUNNER_TEMP/model-lifecycle-probe:$cp" pl.localagent.ai.TestImportedSelection072 | tee result/native-runtime/model-import-adapter072.txt
    python3 qa-work/model-import072/inject_import072.py
  else
    javac -source 8 -target 8 -encoding UTF-8 -cp "$cp" -d "$RUNNER_TEMP/model-lifecycle-probe" qa-work/setup072/TestSetupLoad072.java
    java -Xmx128m -cp "$RUNNER_TEMP/model-lifecycle-probe:$cp" pl.localagent.ai.TestSetupLoad072 | tee result/native-runtime/model-setup-load072.txt
    python3 qa-work/setup072/inject_setup072.py
  fi
  sha256sum bob-android/src/pl/localagent/ai/MainActivity.java | tee -a result/qa-injections.txt
fi
# Separate, previously proven synthetic HTTP cuts; never combine.
if [[ "${BOB_MATRIX_ID}" = combined-continuity073 ]]; then
  export BOB_DISPOSABLE_HISTORY=1
  sha256sum qa-work/unfulfilled-combined073/{android_combined073.py,inject_output073.py,scoped_cleanup.sh} | tee -a result/qa-injections.txt
  BOB_DISPOSABLE_HISTORY=1 python3 qa-work/unfulfilled-combined073/inject_output073.py --test-only
  echo '276abb43481e292c070afd0c7566772292bec069f65cf79668ed646f13093a4c  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
elif [[ "${BOB_MATRIX_ID}" = web-dialog073 ]]; then
  export BOB_DISPOSABLE_HISTORY=1
  sha256sum bob-android/src/pl/localagent/ai/{PublicWeb,PublicSearchTransport071,VisibleEvidence}.java | tee -a result/qa-injections.txt
  BOB_DISPOSABLE_HISTORY=1 python3 qa-work/dialog073/inject_dialog073.py --test-only
  sha256sum bob-android/src/pl/localagent/ai/{PublicWeb,PublicSearchTransport071,VisibleEvidence}.java | tee -a result/qa-injections.txt
fi
if [[ "${BOB_MATRIX_ID}" = context-handoff075 ]]; then
  export BOB_DISPOSABLE_HISTORY=1
  echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
  echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
  python3 qa-work/context-handoff075/inject074.py --test-only
  echo '68d266c228bed1807f0761d51570c2139c21764b88c9d74108517acf49f4ba19  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
  echo '9112bb0ba07e538fa1229dabbc3ebc3b6f3cce1d4b2c4fac682c22db0762fcbd  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
  echo 'b7ab93ace3190964c31e8924e0b64a5351e925beac380d85291c6bb07a4e24fd  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
elif [[ "${BOB_MATRIX_ID}" = unmet-choice075 ]]; then
  export BOB_DISPOSABLE_HISTORY=1
  echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
  echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
  python3 qa-work/unmet-choice075/inject074.py --test-only
  echo '68d266c228bed1807f0761d51570c2139c21764b88c9d74108517acf49f4ba19  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
  echo '9112bb0ba07e538fa1229dabbc3ebc3b6f3cce1d4b2c4fac682c22db0762fcbd  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
  echo 'b7ab93ace3190964c31e8924e0b64a5351e925beac380d85291c6bb07a4e24fd  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
elif [[ "${BOB_MATRIX_ID}" = dated-table075 ]]; then
  export BOB_DISPOSABLE_HISTORY=1
  echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
  echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
  python3 qa-work/dated-table075/inject075.py --test-only
  echo '3e789039c26baa7942de20b58132acad4e41eb5c9e70e6a516c11102c9c5d3b9  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
  echo '66f31ff1834a9d8c1ad88e9d761fa4318edd4077ead6fa27131c86c7aaf2c371  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
  echo 'b7ab93ace3190964c31e8924e0b64a5351e925beac380d85291c6bb07a4e24fd  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
fi
# Accepted 076 native gates: separate exact synthetic loopback transport fixtures.
case "${BOB_MATRIX_ID}" in
  research-combined076)
    export BOB_DISPOSABLE_HISTORY=1
    echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'b52c3706249cb690d80bf0f0472caf9d199f3aa18bb489134df5c6ba0edebded  bob-android/src/pl/localagent/ai/ResearchChecks059.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '8698e4c0ea48b6700dffc13145fe10b5d7d915f07736c700be01150434499f29  bob-android/src/pl/localagent/ai/ResearchRefresh054.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'b7ab93ace3190964c31e8924e0b64a5351e925beac380d85291c6bb07a4e24fd  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/research-combined076/inject076.py --test-only
    echo '2c684b63bed32ffab1a7aee32f1a96a0ae74f1872f22dc080a345cc8fae9a562  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'a112b7a5bd67af410a69542379eacf76065e5c4edbbedf1f1ac0a5f6d7d948d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'b52c3706249cb690d80bf0f0472caf9d199f3aa18bb489134df5c6ba0edebded  bob-android/src/pl/localagent/ai/ResearchChecks059.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '8698e4c0ea48b6700dffc13145fe10b5d7d915f07736c700be01150434499f29  bob-android/src/pl/localagent/ai/ResearchRefresh054.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'b7ab93ace3190964c31e8924e0b64a5351e925beac380d85291c6bb07a4e24fd  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '80603e2dea88a12dbb269ebfb91cf365f0bd04ccfa32d6f3d4802a09a95841e9  bob-android/TestResearchChecks059.java' | sha256sum -c | tee -a result/qa-injections.txt
    test ! -e bob-android/src/pl/localagent/ai/TestResearchChecks059.java && test ! -L bob-android/src/pl/localagent/ai/TestResearchChecks059.java
    cp bob-android/TestResearchChecks059.java bob-android/src/pl/localagent/ai/TestResearchChecks059.java
    echo '80603e2dea88a12dbb269ebfb91cf365f0bd04ccfa32d6f3d4802a09a95841e9  bob-android/src/pl/localagent/ai/TestResearchChecks059.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'd45c3d63e90ac382804cfe332c7e893d2cd9e62fa69859bdd7173676b2d64629  bob-android/TestResearchAudit059.java' | sha256sum -c | tee -a result/qa-injections.txt
    test ! -e bob-android/src/pl/localagent/ai/TestResearchAudit059.java && test ! -L bob-android/src/pl/localagent/ai/TestResearchAudit059.java
    cp bob-android/TestResearchAudit059.java bob-android/src/pl/localagent/ai/TestResearchAudit059.java
    echo 'd45c3d63e90ac382804cfe332c7e893d2cd9e62fa69859bdd7173676b2d64629  bob-android/src/pl/localagent/ai/TestResearchAudit059.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '5cf1338ed4ab8a2d89177b876ed63b0e508524ca2b028eeab29e61919cff50b8  bob-android/TestResearchStop059.java' | sha256sum -c | tee -a result/qa-injections.txt
    test ! -e bob-android/src/pl/localagent/ai/TestResearchStop059.java && test ! -L bob-android/src/pl/localagent/ai/TestResearchStop059.java
    cp bob-android/TestResearchStop059.java bob-android/src/pl/localagent/ai/TestResearchStop059.java
    echo '5cf1338ed4ab8a2d89177b876ed63b0e508524ca2b028eeab29e61919cff50b8  bob-android/src/pl/localagent/ai/TestResearchStop059.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  table-identity076)
    export BOB_DISPOSABLE_HISTORY=1
    echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '068161d6c05e8b07c0a67335942654a13aa711cc5378d5e7a5dcb4ab6fef095e  bob-android/src/pl/localagent/ai/ResearchAudit059.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'e456122e59b195ed034e1c5657cbb759959b693f2eaa790ca37f8356f1a1fad0  bob-android/src/pl/localagent/ai/TableSchema075.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '0f51c2dbc740f694c512735f78a2a12ae5d87c7bc44e5d26f98f726f78f3c56f  bob-android/src/pl/localagent/ai/TableComparison075.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '60e263a800727de18319d173ba293cdd3ada3580cb60db0ad5a26281d1494d94  bob-android/src/pl/localagent/ai/VisibleEvidence.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'e0515c442653cbc727ca4876615dff4b601c51e263fad784349d7d8c6c2e5602  bob-android/src/pl/localagent/ai/WebTables055.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'c33fd2d0ad05e889f8055fc7812f702fdcc06f24a020aff956db6c352210c4e8  bob-android/src/pl/localagent/ai/ResearchTableRows069.java' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/table-identity076/inject076.py --test-only
    echo 'fec32e8d45435c9c46ab1f6b804ced1dbb74eb8439f4a966bce53dc5e1964c3b  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'a94fe7bd8112af5e167025247218f9a1e012e93b151a17bdf6ce31a958d80208  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '068161d6c05e8b07c0a67335942654a13aa711cc5378d5e7a5dcb4ab6fef095e  bob-android/src/pl/localagent/ai/ResearchAudit059.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'e456122e59b195ed034e1c5657cbb759959b693f2eaa790ca37f8356f1a1fad0  bob-android/src/pl/localagent/ai/TableSchema075.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '0f51c2dbc740f694c512735f78a2a12ae5d87c7bc44e5d26f98f726f78f3c56f  bob-android/src/pl/localagent/ai/TableComparison075.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '60e263a800727de18319d173ba293cdd3ada3580cb60db0ad5a26281d1494d94  bob-android/src/pl/localagent/ai/VisibleEvidence.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'e0515c442653cbc727ca4876615dff4b601c51e263fad784349d7d8c6c2e5602  bob-android/src/pl/localagent/ai/WebTables055.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'c33fd2d0ad05e889f8055fc7812f702fdcc06f24a020aff956db6c352210c4e8  bob-android/src/pl/localagent/ai/ResearchTableRows069.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  *) ;;
esac
# Accepted 074 feature gates: isolated QA instrumentation only.
case "${BOB_MATRIX_ID}" in
  certainty074)
    export BOB_DISPOSABLE_HISTORY=1
    echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/certainty074/inject074.py --test-only
    echo 'c73705cbf43b8afc82cd786172ad0b7a90e4a51504847f93783c37e39662cadb  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'a55baf6e5645462a520d7a57aa30d8cddfa8675652b36c0a985989349a9e0099  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  owner074)
    export BOB_DISPOSABLE_HISTORY=1
    echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/owner074/inject074.py --test-only
    echo '3c234c607b3d86714f023c12f660b34ea82da6793e008eadf3447050f313ae2c  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '011c99f1210d39fd9b730f067ed1b4ed52c8b77e93d4b62fedc4751c570ca024  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  details074)
    export BOB_DISPOSABLE_HISTORY=1
    echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/details074/inject074.py --test-only
    echo 'fd44c2d5d824970939e33def220fac0821a1ab5398a5172e8f8293c50caa987f  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '0f60b8183557781e0de8f0118e4b93af883894eb23d2e561e1756dcbddb215fb  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  model-label074)
    export BOB_DISPOSABLE_HISTORY=1
    qa_json="$RUNNER_TEMP/json-20240303.jar"
    curl --fail --location --proto '=https' --max-time 60 https://repo.maven.apache.org/maven2/org/json/json/20240303/json-20240303.jar -o "$qa_json"
    echo "3cf6cd6892e32e2b4c1c39e0f52f5248a2f5b37646fdfbb79a66b46b618414ed  $qa_json" | sha256sum -c -
    common="$ANDROID_HOME/platforms/android-35/android.jar:$PWD/bob-android/vendor/jsoup-1.24.1.jar"
    mkdir -p "$RUNNER_TEMP/final074-native-classes" "$RUNNER_TEMP/final074-native-probe" result/native-runtime
    find bob-android/src -name '*.java' -print > "$RUNNER_TEMP/final074-native-sources.txt"
    javac -source 8 -target 8 -encoding UTF-8 -cp "$common" -d "$RUNNER_TEMP/final074-native-classes" @"$RUNNER_TEMP/final074-native-sources.txt"
    cp="$qa_json:$RUNNER_TEMP/final074-native-classes:$common"
    javac -source 8 -target 8 -encoding UTF-8 -cp "$cp" -d "$RUNNER_TEMP/final074-native-probe" qa-work/model-selection074/TestModelSelectionSnapshot073.java
    java -Xmx128m -cp "$RUNNER_TEMP/final074-native-probe:$cp" pl.localagent.ai.TestModelSelectionSnapshot073 | tee result/native-runtime/model-label074-jvm.txt
    echo 'b7ab93ace3190964c31e8924e0b64a5351e925beac380d85291c6bb07a4e24fd  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'ed59db92f43fcc2963d4664a00c3f5982a535995cdc943d9375038ed3d9f763b  bob-android/src/pl/localagent/ai/SafeModelImport072.java' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/model-selection074/inject_import072.py
    echo '08cdcb5e13f9abeca5547df66bda3ee9e7f5b9b91608de5b2f3f3567fae0fa7f  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '8f24afd6dd158704eb869ba427a2c435d25df4f55fdcd7d927df9e59304aaae7  bob-android/src/pl/localagent/ai/SafeModelImport072.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  model-stop074)
    export BOB_DISPOSABLE_HISTORY=1
    qa_json="$RUNNER_TEMP/json-20240303.jar"
    test ! -e "$qa_json" && test ! -L "$qa_json"
    curl --fail --retry 0 --proto '=https' --max-time 60 --max-filesize 78332 https://repo.maven.apache.org/maven2/org/json/json/20240303/json-20240303.jar -o "$qa_json"
    test "$(wc -c < "$qa_json")" = 78332
    echo "3cf6cd6892e32e2b4c1c39e0f52f5248a2f5b37646fdfbb79a66b46b618414ed  $qa_json" | sha256sum -c -
    common="$ANDROID_HOME/platforms/android-35/android.jar:$PWD/bob-android/vendor/jsoup-1.24.1.jar"
    mkdir -p "$RUNNER_TEMP/final074-native-classes" "$RUNNER_TEMP/final074-native-probe" result/native-runtime
    find bob-android/src -name '*.java' -print > "$RUNNER_TEMP/final074-native-sources.txt"
    javac -source 8 -target 8 -encoding UTF-8 -cp "$common" -d "$RUNNER_TEMP/final074-native-classes" @"$RUNNER_TEMP/final074-native-sources.txt"
    cp="$qa_json:$RUNNER_TEMP/final074-native-classes:$common"
    javac -source 8 -target 8 -encoding UTF-8 -cp "$cp" -d "$RUNNER_TEMP/final074-native-probe" qa-work/explicit-model-stop074/TestExplicitStop074.java qa-work/explicit-model-stop074/SlowOwnedChild074.java
    java -Xmx128m -cp "$RUNNER_TEMP/final074-native-probe:$cp" pl.localagent.ai.TestExplicitStop074 | tee result/native-runtime/model-stop074-jvm.txt
    echo 'b7ab93ace3190964c31e8924e0b64a5351e925beac380d85291c6bb07a4e24fd  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/explicit-model-stop074/inject_stop074.py
    echo '5c04cc9a166f8eab0ca6c02e6c08bc1d253b71e991fed61f0c710a370d07b37b  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  health074)
    export BOB_DISPOSABLE_HISTORY=1
    echo 'b7ab93ace3190964c31e8924e0b64a5351e925beac380d85291c6bb07a4e24fd  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/pending-health-android074/inject_android.py
    echo '59e5b60ee073a8f50a079ac1b7ea471242dba4ffcdae87642be9a9dfa0fe2488  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  arithmetic074)
    export BOB_DISPOSABLE_HISTORY=1
    echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/arithmetic074/inject074.py --test-only
    echo '432ce86863cdcfe6658c5c783ab34315f2b2f49d23cede997f19c6f14d5025db  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'c8e189e140701059c2d59dfbd07644275eb465ea3e53dd99bb90894006d9d22a  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  aspect074)
    export BOB_DISPOSABLE_HISTORY=1
    aspect_base='8781b99921403f4fffbe1442b7ab144912d8b6ad'
    git fetch --no-tags --depth=1 origin "$aspect_base"
    test "$(git rev-parse "$aspect_base")" = "$aspect_base"
    git cat-file blob "$aspect_base":bob-python/material_photo.py | sha256sum | grep -Fx 'd04ca922b2b62f3eeee9ca11a43ead53cd33cc58704327cbc6891c1da584874c  -'
    test "$(git rev-parse "${aspect_base}^{tree}")" = c3aaa2f881ea5a200e7084a54f745b04f6bc9c65
    test ! -e bob-android/src/pl/localagent/ai/PhotoMaterialEngineBaseline074.java
    test ! -e bob-android/src/pl/localagent/ai/BaselineSquare074.java
    python3 - "$aspect_base" <<'PYASPECT'
import hashlib,pathlib,subprocess,sys
base=sys.argv[1];old=subprocess.check_output(['git','cat-file','blob',base+':bob-android/src/pl/localagent/ai/PhotoMaterialEngine.java']);sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(old)=='a55deb5eb9db91c97125941dcbf7326229c5cbc0d52af732f5653608e0fe5ca5';tag=b'final class PhotoMaterialEngine {';assert old.count(tag)==1
renamed=old.replace(tag,b'final class PhotoMaterialEngineBaseline074 {');assert sha(renamed)=='a1fe2655ad007ecbd84989e889eb99c7b37681f63e82ab7e093214f787874ee4';pathlib.Path('bob-android/src/pl/localagent/ai/PhotoMaterialEngineBaseline074.java').write_bytes(renamed)
PYASPECT
    cp qa-work/photo-square-aspect074/BaselineSquare074.java bob-android/src/pl/localagent/ai/
    echo '03cf373d860de35eb026763904550728e631df62085fb69e3541f27894c88a0a  bob-android/src/pl/localagent/ai/BaselineSquare074.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'a1fe2655ad007ecbd84989e889eb99c7b37681f63e82ab7e093214f787874ee4  bob-android/src/pl/localagent/ai/PhotoMaterialEngineBaseline074.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  independent-anchor078)
    export BOB_DISPOSABLE_HISTORY=1
    echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '4b8bd07904f6ff919b323d176a9fe41c022173c7adc8d15a2d98212f56cdee56  qa-work/anchor077/inject077.py' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/anchor077/inject077.py --test-only
    echo '2898957862995c326ac935224d0f74ecdb19599252839e89f357e782768d93e3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '2c1c14b8565436e14341a00aa2c29ac9f5f597921e5abe94a374f6d85c3a6f8b  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'b7ab93ace3190964c31e8924e0b64a5351e925beac380d85291c6bb07a4e24fd  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  claim-copy078)
    export BOB_DISPOSABLE_HISTORY=1
    echo '333b72620b9dfa94e34b52a393d9cf41842e815abd7a64cae591bdc21af72b9e  bob-android/src/pl/localagent/ai/PublicSearch.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '95791f41449e0c3166298eda640003a8a9f7880a117b5ce229494afcd35039d3  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '9d8eaf2ca90803b13a9d034c2ee56974e29912ba85e6d360a38d1ea83a7c418e  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '0749d02ff8fb6ad50f8cd445e64f104c1cac3bee977216b52f1f8bcba6ff313a  qa-work/claim-copy078/inject078.py' | sha256sum -c | tee -a result/qa-injections.txt
    python3 qa-work/claim-copy078/inject078.py --test-only
    echo 'b2c6ba3ca6cfbc413a6187d70b7336666f55b583c0db1de6048005f26d905a46  bob-android/src/pl/localagent/ai/PublicSearch.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '17e8e9962d2ff0ff63a8efbb71ac7718f983d336b7502da8274e9eac3ca7be4f  bob-android/src/pl/localagent/ai/PublicSearchTransport071.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo '9710c0a9d0c8cd41b3a5700d0333a441f5df2d00fd96636a99665ae1324b3375  bob-android/src/pl/localagent/ai/PublicWeb.java' | sha256sum -c | tee -a result/qa-injections.txt
    echo 'b7ab93ace3190964c31e8924e0b64a5351e925beac380d85291c6bb07a4e24fd  bob-android/src/pl/localagent/ai/MainActivity.java' | sha256sum -c | tee -a result/qa-injections.txt
    ;;
  *) ;;
esac
