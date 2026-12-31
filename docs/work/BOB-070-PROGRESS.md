# Bob 0.70: architecture development checkpoint

Baseline: released 0.69, commit 585aa1aca374452701db42b87dd046553fb8e31a. The release completed 2240 Windows regression tests without skips and 13 Android test groups. Android results are emulator results, not physical Galaxy S25 Ultra results.

The 0.70 development branch is **not a release**. The first staged change is an optional bounded typed dataflow application generator: linked numeric inputs, arithmetic, comparisons, conditional logic and multiple outputs. A host-confirmed plan produces a candidate source archive, verifies its exact contents, and separates review/keep/build. No arbitrary generated code is executed; the current adapter is not yet connected to a production free-text model. The isolated test application was actually compiled with the Android SDK and verified by local tests; native emulator interaction remains a separate requirement. The stage must not change ordinary chat behavior by default.

Local read-controller pilot now integrated in the staging app: explicit opt-in, exact preview and separate run/cancel/resume. Actual localhost authenticated HTTP cancellation/restart completed six measured steps without repeating the first verified read, originals unchanged. Android SDK compiled 630 Java source files. Windows native handle-based local NTFS proof, native Android UI, protected-key runtime and browser DOM still pending. No claim beyond typed literal comparison.

Conversation recovery on the Python/Windows host: actual photo-only (no text model) mode now preserves paired user/assistant history and clarifies unresolved follow-ups without speculative web search. Actual loopback error classification and normal successful conversation regression tests passed locally; native Android equivalent remains future work.

Main architectural direction:
- Natural-language goals with a clearly typed plan, explicit effect scope, verified tool result and recovery of only unfinished work.
- Local-first processing for ARM64 Android with approximately 5 GiB available memory, Windows in parallel. No assumption that Linux timing or emulator RAM equals a physical phone.
- A shared controller for local reads, app source candidates, public research, geometry revisions and private experience retrieval. Model suggestions and stored memories are advisory until a host-accepted scope permits a real action.
- Real measured model trials before changing model selection. An official Gemma E4B/LiteRT test on an incompatible sandbox failed before inference because the runtime lacked expected CPU topology. An isolated standard Linux runner has successfully passed native initialization and a pinned model integrity check; bounded resource and held-out task testing are pending.
- No automatic publication, installation, paid service, private data export or arbitrary execution.

Acceptance: new unseen practical tasks, exact result validation and honest holds; native Android and Windows tests, migration and preservation of old data, no regression, no routine intermediate APK. Release only after a substantial demonstrated capability gain.
