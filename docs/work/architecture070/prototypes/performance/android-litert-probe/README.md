# LiteRT-LM 0.21 Android native ABI feasibility — HOLD

This is a non-production, no-model native ABI diagnostic. It does not initialize Engine, load any model, generate tokens, exercise GPU/NPU, or establish RAM requirements on a physical S25 Ultra. Existing Bob Java/manual D8 build and selected model remain unchanged.

## Actual verified static observations
Official Maven AAR (9,777,517 bytes), YNNPACK (12,255,923 bytes), GPU (6,236,364 bytes) downloaded separately from Google Maven and SHA-256 verified. Archive CRCs, each member byte length/hash, real ELF headers, dependencies, and vendor class descriptors inspected. See archive-inspection.json, native-static.log, and official metadata. The main and YNNPACK AARs contain authentic arm64-v8a and x86_64 vendor native libraries; GPU AAR is separate and intentionally not included in this CPU ABI-only probe. The main AAR minimum SDK 24. License files and third-party notices retained in disposable APK assets if a runner builds it. Both package licenses declare Apache-2.0; exact bundled notices must be retained for redistribution. No binary is included in this evidence.

Main AAR Java bytecode major 69 (Java 25) for Engine, EngineConfig, JNI and related classes. Direct POM dependency coordinates: com.google.ai.edge.litert:litert-ynnpack:2.5.0, litert-gpu:2.5.0, Gson 2.14.0, kotlin-reflect 2.4.0, kotlinx-coroutines-android 1.11.0. YNNPACK depends on litert-api 2.5.0; that POM lists androidx.lifecycle-runtime 2.10.0, Guava 33.5.0-android and coroutines-guava 1.8.0. Coroutines core-jvm 1.11.0 lists jetbrains annotations 23.0.0, stdlib 2.2.20; reflect requires Kotlin 2.4.0 resolution. Official Maven Central had HEAD for reflect and stdlib but SHA256 sidecar not available; full Gradle dependency resolution and locking are **not** verified. No legacy D8 compatibility assertion: official Android Kotlin support table calls out D8/R8 9.1.29 for Kotlin 2.4. The proposed runner records old D8 exact vendor jar result separately; even a success is not a full Kotlin runtime closure.

## Proposed actual test
Manual SDK35/Build-Tools36 probe compiles just Java8-authored probe (not official Java25 Kotlin code), includes exact CPU vendor JNI and core ELF (both ABIs), and invokes the official exported JNI method nativeSetMinLogSeverity with vendor ERROR and WARNING constants. Worker checks actual mapped libraries; test verifies distinct host+two worker PIDs, sends worker-only STOP, awaits Binder death, then binds again and actually calls vendor JNI again. No permissions required, no model files. Exact x86_64 native emulator on standard public Linux GitHub-hosted runner with KVM; ARM64 ELF inspection is static only. Exit/timeout, distinct PIDs, two genuine Binder deaths and both actual native responses required. On failure report actual diagnostic; no automatic retry. Local tests only verified structure and pinned native extraction; no Android runtime execution occurred here because SDK/emulator unavailable.

Workflow is a text proposal, not activated; root review/explicit isolated branch only. No recurring trigger, no secrets, no model, no paid runner, no artifact storage. SHA/base64 proof logs only. No package published or delivered. The isolated test's manifest has no Internet permission and uses a disposable signing key. Official Android tool package installations are limited to existing standard-runner SDK/official API35 x86_64 emulator image. No use of private device.

## Primary sources
- https://github.com/google-ai-edge/LiteRT-LM/blob/v0.21.0/docs/api/kotlin/getting_started.md
- https://github.com/google-ai-edge/LiteRT-LM/blob/v0.21.0/kotlin/java/com/google/ai/edge/litertlm/Engine.kt
- https://github.com/google-ai-edge/LiteRT-LM/blob/v0.21.0/kotlin/java/com/google/ai/edge/litertlm/LiteRtLmJni.kt
- https://developers.google.com/edge/litert-lm/android
- https://developer.android.com/build/kotlin-support
- https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- Exact Maven source URLs/hash/size in metadata files; public POM hash only. 

After successful native-only proof, next separate gate is modern Gradle Kotlin/AGP exact dependency lock + real Kotlin Engine API no-model configuration, then ARM64 model-bearing lifecycle and actual device RAM budget on authorized hardware. Neither step is yet verified.
