# Root 0.59 compatibility correction — 30 December 2026

Aggregate regressions found a genuine command-routing conflict: the new package-information intents intercepted the legacy unscoped npm and PyPI command forms. Preserve legacy commands, including license and legacy source links. New added detail intents are now explicit and scoped npm remains supported.

- `Sprawdź pakiet express w npm` remains the older registry metadata command (legacy behavior).
- `Sprawdź zależności pakietu vite w npm` invokes new dependency counts and latest metadata. `Sprawdź pakiet @types/node w npm` invokes scoped support.
- `Sprawdź pakiet sampleproject w PyPI` remains legacy metadata; `Sprawdź dystrybucje pakietu godot-parser w PyPI` invokes new distribution/yanked counts.
- Catalog examples and tests updated to match. No MainActivity/chat_agent changes required for this fix.

Exact amended cumulative root Windows commit cb0683500c96c67cd4a321039974c91269154559, Android f04bcf32e12903ad7aa4ae78a7aa465868d80302. Runtime files changed since earlier root handoff: bob-python/pypi_info059.py, bob-python/npm_info059.py, bob-python/catalog_search059.py; bob-android/src/pl/localagent/ai/PypiInfo059.java, bob-android/src/pl/localagent/ai/NpmInfo059.java, bob-android/src/pl/localagent/ai/CatalogSearch059.java. Fresh local 542 tests passed and Android Java compile passed. Compatibility runs now underway: Windows 52761159090 / 52761164982; Android 52761171778 / 52761179048 / 52761183876 / 52761191575. Previous root candidate run suites diagnosed some public service read failures (safe hold; root cause not yet established), one migration QA-only stale log path (fixed, not app failure), and the registry command conflict. Retest against combined source at handoff; avoid replacing Work changes. One shared release after exact merged tests; no key or installer here.
