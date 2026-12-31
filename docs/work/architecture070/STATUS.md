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
