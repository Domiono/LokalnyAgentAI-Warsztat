# Bob 0.59 — Pracuś handoff, 30 December 2026

Root batch completed 20 independently verified functions; no APK or Windows release yet. This note contains only public test and source references. Work continues on separate branches; do not overwrite those branches. One deployment after integrated verification.

## Exact root functional heads
- Windows: ee0da40c92c94d8d03ce648a1f636959bd46bae0 (bob/windows-catalogsearchqa-0.59)
- Android: 50f5149e11e87a2b9ac524f1e9d36856b3c9cb61 (bob/android-catalogsearchqa-0.59)
- Work compatibility observed through WebP (#19) at f754165913f3a1dc1befb5cd3b9a73e8e24bcee1. For #20 compare the above branches, and preserve Work modifications. #20 runtime files: bob-python/catalog_search059.py, bob-python/tool_catalog058.py, bob-android/src/pl/localagent/ai/CatalogSearch059.java, bob-android/src/pl/localagent/ai/ToolCatalog058.java. The existing MainActivity and chat_agent did not need changes for #20.

## Verified test coverage (separate real Windows browser and Android emulator, no physical S25 measurement)
1. select prior results, 2. GitHub languages, 3. GLB bounds, 4. Commons image lookup, 5. WAV mono, 6. GLB index bounds, 7. Godot collision shapes, 8. OBJ index audit, 9. PNG channel extraction, 10. normal vector audit, 11. GitHub revision comparison, 12. GLB weights, 13. UID sidecars, 14. PyPI metadata, 15. WAV edge fade, 16. Godot groups, 17. Godot masks, 18. npm metadata, 19. WebP headers, 20. searchable editable command catalog.

Root full fresh local tests: 542; Android Java 8 source compile. #20 actual individual CI: Windows 52757139847, Android 52757145935. Aggregate candidate QA now running: Windows 52758489806, 52758547735, 52758557271, 52758564893 (151 routes incl upgrade); Android 52758573483, 52758581746, 52758589941, 52758599422 (20 feature routes), 52758606435 (0.58→0.59 migration with ephemeral QA key). The aggregate results must be revalidated against final merged Work source, not claimed for branches already in flight.

Public QA-only base trees: Windows bdc77157d78f193977748f7a0043883b3e20ea3b; Android ef7c6d54b736b64e439050f6e9a4031f3c46afa5. Reusable workflows .github/workflows/bob-windows-candidate-{old-a,old-b,old-c,new}-059.yml and bob-android-candidate-{1,2,3,4,upgrade}-059.yml. No production key, personal data or competing installer in these commits.
