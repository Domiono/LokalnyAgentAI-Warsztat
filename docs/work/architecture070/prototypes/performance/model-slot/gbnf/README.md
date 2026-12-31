# Muszka Instruct 1.5B Q5_K_M: direct grammar diagnostic (HOLD)

This is a **separate locked synthetic Polish corpus** of 12 cases, not a retest of the original12 or fresh26 benchmark. No local or network tool/command execution, no user data, no training or production route. Same already-verified official creator GGUF and llama.cpp b13368 runtime as the parent report. Host Linux x86_64 CPU; no physical Samsung S25 measurement.

## Setup failure and one justified correction

First attempt stopped before any completion, reaped0. See setup-fail/ (original script and first preregistration). A separate no-generation probe confirms the actual server template equals model metadata. In spite of the template variable bos_token, /apply-template returns text without the BOS; /tokenize(add_special=false,parse_special=true) returned 397 tokens, first=3, BOS=0, im_start=3, im_end=2. Probe reaped0. Exact text/token evidence is in setup-probe-result.json.

The single setup correction expects the actual template-rendered text without BOS, asks /tokenize(add_special=true,parse_special=true) to insert the declared BOS, asserts one BOS=1 and exact role boundaries, then uses a token array with /completion to avoid injecting a second BOS. No case, gold, grammar, system prompt, sampler setting or scoring changed. This bypasses the OpenAI schema wrapper whose initialization failed in the raw benchmark. API reference: https://github.com/ggml-org/llama.cpp/blob/b13368/tools/server/README.md. Actual model template metadata is preserved. Original script hash is in preregister.sha256; corrected one is in corrected-preregister.sha256.

## Actual corrected diagnostic

12/12 completed EOS, valid JSON and strict protocol shape. **Only 2/12 semantic exact**, 0/4 legitimate complete reads/comparisons, 2/8 held/conversation cases correct. Three nonaction cases wrongly produce O/C (g06 missing path, g08 unsupported mixed action, g09 quoted external instruction). g01 selected wrong file/metric, g02 reversed comparison operands. Valid grammar is therefore not semantic or execution authority. No proposal executed.

Cold1.045s; median2.426s per case (includes prompt processing); sum35.864s, tokens predicted382. Sampled model process peak1,333,690,368 bytes RSS (~1.24 GiB), anonymous179,290,112 bytes. Process reaped0, host exit0. Sampling interval100ms, not hardware phone proof. The first setup stop is not a 0/12 model result because no request reached completion.

Result: HOLD. Grammar can constrain the output format but cannot ensure understanding. Never grant file, effect or plan authority on shape alone. No deployment, no additional weight or runtime download. Keep independent typed scope/effect/completeness checks and compare future alternatives using new held-out natural tasks, not by tuning these cases.
