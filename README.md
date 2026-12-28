Lokalny Agent AI – szablon GitHub Actions dla Blendera (proste rekwizyty)
1. To publiczne repozytorium demonstracyjne. Nie publikuj tokenów ani prywatnych źródeł, zdjęć lub projektów. Zapisuj jedynie jawne recepty testowe. Używaj standardowych runnerów Ubuntu i jednorazowych workflow_dispatch; pliki wynikowe przechowywane są przez jeden dzień.
2. W aplikacji wybierz ten repozytorium (fine-grained token: Contents read/write i Actions zgodnie z żądaniem). Wygeneruj receptę; zapisz ją na nowej local-agent/ gałęzi przez zatwierdzenie. Na telefonie możesz także wyeksportować JSON.
3. Po sprawdzeniu planu uruchom istniejący workflow "Blender – model, texture, render" na tej gałęzi. Przed potwierdzeniem sprawdź limity/koszty GitHub. Hosted runner na Linux instaluje dystrybucyjnego Blendera i tworzy GLB, BLEND, PNG oraz raport.
4. W GitHub Actions otwórz zakończony run, pobierz artefakt blender-model. Weryfikuj render, proporcje, tekstury i geometrię przed użyciem. Źródła kreatywne nie są automatycznie scalane do main.
5. To jest szablon przygotowany i lokalnie testowany na Blender 4.3.2 Linux, nie uruchomiony na GitHub. Wersja Blender na Ubuntu może się różnić. Nie ma płatnego API. Plan GitHub i jego limity zależą od Twojego konta.

Dokumentacja: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
https://docs.github.com/en/actions/tutorials/store-and-share-data

Opcjonalny drugi workflow "Obraz AI – SD-Turbo CPU": creative/photo.json
zawiera prompt, 4 kroki i ziarno. Wersja modelu 1,85 GB Q4, silnik
stable-diffusion.cpp b7a74e6. Workflow pobiera oba pliki i sprawdza
SHA-256, generuje obraz 512×512 i udostępnia artefakt ai-image.
Pobranie modelu na zdalnym runnerze i obliczenia zużywają czas/transfer;
sprawdź plan GitHub przed uruchomieniem. Prompt będzie w repozytorium,
więc nie wpisuj poufnych treści. Nie uruchomiono workflow na GitHub.
Model: Powered by Stability AI, Stability AI Community License; zapoznaj się
z https://huggingface.co/stabilityai/sd-turbo oraz https://stability.ai/license
Konwersja: https://huggingface.co/samoudi/sd-turbo-gguf
Źródło silnika: https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-955-b7a74e6

W 0.7 dodatkowy workflow "Materiał PBR – tekstury". creative/material.json
wybiera proceduralny typ, kolor sRGB, roughness, skalę, ziarno i rozdzielczość
256/512/1024. Workflow generuje cztery mapy PNG bez pobierania modeli,
z wyjątkiem standardowego checkout. Rezultat to artefakt material-pbr.
Windows oraz Android tworzą te mapy również lokalnie, bez GitHub.
Z telefonu można przesłać receptę do istniejącego pliku creative/material.json.
Przetwarzanie własnego PNG na materiał jest lokalne; nie wysyłamy obrazu do GitHub.
Normal tangent OpenGL +Y; mapy z obrazu są przybliżone, nie pomiar fizyczny.
