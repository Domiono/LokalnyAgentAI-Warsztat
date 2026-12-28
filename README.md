# Lokalny Agent AI – warsztat demonstracyjny

Publiczne repozytorium z narzędziami: Blender (modele 3D), materiały PBR i obrazy AI. Służy wyłącznie do jawnych demonstracji. **Nie publikuj tutaj prywatnych projektów, zdjęć, danych osobowych ani tokenów.** Recepty, logi i wyniki mogą być dostępne publicznie.

## Szybka próba bez konfiguracji aplikacji

1. Zaloguj się do GitHuba jako właściciel repozytorium.
2. Otwórz zakładkę [Actions](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions).
3. Wybierz na początek „Materiał PBR – tekstury”, kliknij **Run workflow**, wybierz `main` i potwierdź.
4. Po udanym wykonaniu otwórz jego stronę i pobierz artefakt `material-pbr`.

Do uruchomienia gotowego demo w przeglądarce nie trzeba oddzielnego tokenu aplikacji.

## Wyniki rzeczywistych prób – 28.12.2026

| Narzędzie | Wynik | Artefakt |
|---|---|---|
| [Blender](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52275599213) | Zaliczone, 53 s; Blender 4.0.2 | `blender-model`: GLB, BLEND, cztery tekstury, PNG i raport weryfikacji. |
| [PBR](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52275360170) | Zaliczone, 15 s | `material-pbr`: cztery powtarzalne mapy 1024×1024, raport. |
| [SD-Turbo](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52275432061) | Zaliczone, 127 s | `ai-image`: obraz 512×512 i raport. |
| [Z-Image-Turbo](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52282611242) | Zaliczone, 975 s generowania; 512×512, 8 kroków | `realistic-image`: PNG i raport. |

Wszystkie cztery pliki ZIP zostały pobrane i zweryfikowane. Artefakty są zachowywane w GitHub przez jeden dzień, więc starsze wyniki mogą wygasnąć. Na `main` workflow są uruchamiane ręcznie na standardowych runnerach Ubuntu; pojedynczy test CPU został przeprowadzony na odrębnej gałęzi QA. Według [dokumentacji GitHub](https://docs.github.com/en/actions/concepts/billing-and-usage) ich czas obliczeń w publicznych repozytoriach jest bezpłatny. Większe runnery i inne usługi mogą podlegać opłatom.

## Realistyczne obrazy

Wybierz [Zdjęcia realistyczne – Z-Image-Turbo](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/workflows/photo-real.yml), kliknij **Run workflow** na `main` i wybierz `recipe`, `portrait` lub `street`. W aplikacji 0.7 możesz użyć tego samego `creative/photo.json` i wybrać ten workflow na swojej gałęzi. Zachowuje opis i seed, ale ustala profil 512×512 i 8 kroków. W próbie domu model dał wyraźnie bardziej realistyczne materiały, cienie i detale niż SD-Turbo, kosztem około 16 minut generowania na CPU. Profil 768×768 przekroczył limit czasu; nie jest obecnie domyślnie dostępny. [Portret](https://github.com/Domiono/LokalnyAgentAI-Warsztat/actions/runs/52288497393) fikcyjnej osoby także ukończono (837 s, 512×512, 8 kroków), obraz i archiwum zweryfikowano wizualnie oraz sumami SHA-256. Preset `street` pozostaje bez testu wizualnego. Portret to osobny test QA push, nie fizyczny Android. Szybszy SD-Turbo nadal pozostaje dostępny.

## Połączenie z aplikacją Lokalny Agent AI 0.7

1. Utwórz [fine-grained token](https://github.com/settings/personal-access-tokens/new) z ograniczonym okresem ważności i dostępem zapisu wyłącznie do tego repozytorium: **Contents** oraz **Actions: Read and write**. Nie przyznawaj dostępu do innych projektów.
2. W aplikacji podaj właściciela `Domiono`, repozytorium `LokalnyAgentAI-Warsztat` oraz token lokalnie. Nigdy nie publikuj go w repozytorium ani czacie.
3. Przygotuj jawny opis zasobu. Agent może zapisać receptę do istniejącego pliku `creative/recipe.json`, `creative/material.json` lub `creative/photo.json` na nowej gałęzi `local-agent/…`. Przejrzyj propozycję i zatwierdź.
4. Wybierz odpowiedni istniejący workflow tej gałęzi, przejrzyj plan i osobno zatwierdź uruchomienie. Odczytaj status i otwórz wyniki w GitHub, aby pobrać artefakt. Aplikacja nie scala automatycznie gałęzi z `main`.
5. Obejrzyj render i sprawdź geometrię, skalę oraz tekstury przed ich wykorzystaniem.

Powyższe próby potwierdzają działanie zdalnych narzędzi. Pełny obieg przez zainstalowaną aplikację na fizycznym Androidzie lub Windowsie wymaga osobnego sprawdzenia.

## Materiały i ograniczenia

- Blender tworzy proste rekwizyty z recept deklaratywnych, a nie dowolne fotorealistyczne postacie.
- Materiał PBR: kolor sRGB i mapy normal OpenGL +Y, roughness i height liniowo. Rozdzielczości 256/512/1024; tworzenie proceduralne jest także dostępne lokalnie na Androidzie i Windowsie. Mapy wyprowadzone ze zdjęcia są przybliżeniem, nie pomiarem fizycznym.
- Obraz AI: 512×512, cztery kroki, SD-Turbo Q4 (model ok. 1,85 GB). Workflow pobiera silnik i wagi oraz sprawdza ich SHA-256. Wyniki to wygenerowane obrazy, nie rzeczywiste fotografie.
- Z-Image-Turbo: [model 6B Apache-2.0](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo), [GGUF Q4_K](https://huggingface.co/leejet/Z-Image-Turbo-GGUF), Qwen3 4B Q4_K_M i VAE z przypiętymi rewizjami oraz sumami SHA-256. Test CPU: 512×512, 8 kroków, 975 s; nie potwierdzono lokalnego renderowania na telefonie.
- Szybki model obrazu: Powered by Stability AI, [Stability AI Community License](https://stability.ai/license), [SD-Turbo](https://huggingface.co/stabilityai/sd-turbo), [konwersja GGUF](https://huggingface.co/samoudi/sd-turbo-gguf), [silnik](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-955-b7a74e6).

Dokumentacja: [uruchamianie workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow), [pobieranie artefaktów](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts).
