# Bob — architectural audit and next cycle (2026-12-31)

Baseline: frozen 0.69 group44 (da685d7ae1c8c6a9834e3a1e8ca4c47cae7f7b47).
This research is isolated from release and does not change it. The target is Samsung Galaxy S25 Ultra, Android ARM64, about 5 GiB available RAM; Windows secondary. No physical phone test performed here.

## Root independent offline routing baseline
Actual application State, synthetic project bytes, model deliberately disabled, network request blocked. 13 prompt cases: 5 known syntax pathways verified, 2 unsafe requests held with originals unchanged. Six natural variants: three requested an unmeasured model path, one requested network for a local CSV task, one was held before execution, one reached a model-stub-specific unsupported path. All originals unchanged. No general intelligence success percentage can be inferred from this route-only study. Reproducible script and result JSON alongside. Actual file hash, CSV total, JSON duplicate count and ZIP members/bytes checked.

Source architecture: chat_agent.py 3224 lines / 807 AST if branches; MainActivity.java 9987 lines / 3417 if-parenthesis occurrences; GoalFlow Python 993 lines/327 if, Java 458 lines/341 if. These are size indicators, not a feature count or quality score. Current exact syntax adapters have useful safety, but routing needs a common typed task/tool representation and model authority separation; do not extend with more one-off aliases.

## Next architecture direction
- Define a shared cross-platform typed tool registry (capability/inputs, scope/side effects, safety, preconditions, exact observable result and verifier).
- Choose goals/plans using local lightweight model only where deterministic interpretation cannot suffice. Validate schema, available tool, project scope and user intent against immutable goal; model plans have no authority to run arbitrary commands.
- Durable goal journal, bounded steps/retries, cancellation, verified step result and resume without replay, independent steps can continue after safe failure.
- Keep old routes as compatibility fallback during incremental migration. New unseen tasks and regression, compare true completed results; avoid artificial count-based release.
- Prefer local offline phone pathways, measured resource admission, unload idle model, controlled network docs, optional PC toolchain.
- Save validated procedures/memory with source provenance and scope, and do not call memory training.
- Parallel agent work: intelligence/model/RAM; autonomy; programming; internet; graphics; memory. Root independent QA and integration.
- Freeze 0.69 group44 until actual final CI meets strict release gate. New architecture work isolated; integrate after release, using one coordinated branch, no competing APK. 

## Initial agent experiments (isolated; no release integration)
- Planning: real host Bielik 1.5B produced 0/12 strict unseen Polish typed-plan envelopes in the current planning test. Model selection is not approved by this result. Existing JSON schema initialization also returned HTTP 400. Host peak RSS ~1.75 GiB; not a phone measurement. Qwen trial in progress; license must permit deployment.
- Autonomy: typed local controller, real synthetic process-exit/resume proof. Two independent valid steps completed after invalid WAV (old controller 0/3, prototype 2/3). 8 supported and 8 adversarial inputs; preserved existing authorized read coverage and no unauthorized reads. No model authority or Android parity claim.
- Programming: trusted synthetic C++ compiler diagnostic prototype repaired 2 of 4 fixtures with actual executable tests; 2 uncertain held, unchanged originals. No arbitrary project execution.
- Research: controlled-source fixtures: 11 of 18 intended public requests routed; some retained decoys, including two cases where literal verifier falsely marked only a decoy as full proof. Live provider/DNS unavailable, explicitly not claimed. Current lexical ranking is insufficient; general answerability checks required.
- Graphics: manual reviewed typed operation prototype manipulated three unseen simple objects with real Blender geometry, UV/material/positive manifold checks; rendered edited chair. Not yet autonomous language-to-plan. Current procedural texture generator gave identical maps for different wood species/age requests; must represent such differences or say it cannot.
- Memory: ten explicit scoped lessons survived restart. Existing lexical retriever recovered 0/16 broad paraphrases and correctly held 16 negatives; sparse candidate retrieval did not permit safe automatic execution. Semantic experiments are queued. Memory is not model training.

First meaningful architecture gate: measured local model proposal quality plus host-validated typed planning, exact tool scope and observable proof, with Android parity, mobile resource caps and blind tasks. Do not count individual helper edits or publish a competing installer.

## Evidence update — second audit pass (20:27 Warsaw)
- Local planning baseline: Bielik 1.5B and Qwen Coder 3B each returned 0/12 strict unseen plans. The latter peaked at 3.39 GiB RSS on Linux, median 10.94 s; quoted external instruction produced an unauthorized proposal, never executed. Creativity-specific Qwen schema produced valid JSON 12/12 but only 4/12 exact decisions (1/6 positive, 3/6 safe holds). Do not equate formatting with intent.
- Local read-only dependency controller: 7/7 composition and actual crash/resume test. An independently fabricated checkpoint (8000 Hz → 9000 Hz with new public SHA256 values) was initially accepted despite unchanged source; downstream threshold incorrectly failed. Isolated authenticated envelope now rejects the attack, 13/13 focused tests and child-process resume passed. Native protected key storage and rollback handling still pending; no authorizing effectful execution.
- Memory: actual MiniLM INT8 candidate retrieval top3 12/16, but calibrated exact heldout 0/16 and only 14/16 negatives held. No model promotion. A fresh scoped authority prototype treats recall as advisory, held all nine malicious/irrelevant high-score cases; tested fresh changed media bytes instead of historical values.
- Web retrieval: 13/17 top1 on frozen controlled corpus with MiniLM versus lexical 1/17 and FTS5 6/17, but decoys still top-ranked. Quote provenance alone cannot verify entailment. Independent generic answerability gate 4/4; live search not proven.
- Programming: typed graph of five existing trusted capabilities produced two actual source packages and built signed test APKs (DOCX reading, novel watering calculation/records/CSV). SDK package, permissions and signature verified; extra JVM test checked real watering arithmetic and tamper rejection. No installation or arbitrary app synthesis claim.
- None of these research prototypes is included in 0.69. Frozen exact release still gated separately. Windows 2240 tests passed with no skips; Linux 2240 tests collected, 16 local platform-dependent skips. Emulator Android final matrix pending two groups. No physical S25 measurement.

Next: compare candidate local models and shorter structured proposal approaches; independently test blind goal success; portable authenticated native checkpoint + actual resume; compositional app and geometry operations; safe scoped knowledge retrieval with exact fresh evidence; preserve stable functionality while migrating.

Third graphics experiment: actual Manifold 4.0.0 Apache-2.0 WASM, exact registry integrity. Three independent non-box constructive geometries (perforated wooden disk, tapered hollow stone planter, rounded metal bookend with transverse aperture) produced textured GLB. Actual Blender import confirmed manifold topology, genus, clearance, material maps; repeated GLB hashes identical. Node Linux peak ~56 MiB, 33–93 ms compute each; 5 invalid/unsafe/empty operations held. Generic typed Boolean geometry is promising; natural language model proposal and Android runtime still not verified, so no release claim.
