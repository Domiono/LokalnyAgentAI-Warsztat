"""User-facing capability/readiness answers from facts, not model guesses."""
import re
from natural_chat import fold

def kind(text):
    t=fold(text).rstrip(" ?!.")
    if re.fullmatch(r"(?:(?:a|to|wiec) )?(?:co (?:potrafisz|umiesz|mozesz)(?: robic| zrobic)?|jakie masz mozliwosci|w czym mozesz pomoc|co umiesz robic)",t):return "general"
    if re.fullmatch(r"(?:czy )?(?:potrafisz|umiesz|mozesz) (?:programowac|naprawiac kod|pisac kod|tworzyc programy|kodowac|poprawiac aplikacje)",t):return "code"
    if re.fullmatch(r"(?:czy )?(?:potrafisz|umiesz|mozesz) (?:tworzyc|robic|generowac|wygenerowac) (?:realistyczne )?(?:zdjecia|obrazy|fotografie)",t):return "photo"
    if re.fullmatch(r"(?:czy )?(?:potrafisz|umiesz|mozesz) (?:tworzyc|robic|generowac|wygenerowac) (?:modele 3d|modele przestrzenne)",t):return "model"
    if re.fullmatch(r"(?:czy )?(?:potrafisz|umiesz|mozesz) (?:tworzyc|robic|generowac|wygenerowac) (?:tekstury|materialy pbr)",t):return "material"
    if re.fullmatch(r"(?:czy )?(?:jestes polaczony z githubem|masz dostep do githuba|github jest polaczony)",t):return "github"
    if re.fullmatch(r"(?:czy )?(?:dziala(?: juz)? model(?: tekstowy)?|model(?: tekstowy)? dziala|rozmowa dziala)",t):return "engine"
    return None

def answer(topic,engine,preview,repo,auto=False,platform="windows",managed=False):
    online="Wybrano warsztat GitHub. Nie sprawdzałem teraz połączenia." if repo else "GitHub nie jest połączony. Nadaj dostęp w ustawieniach warsztatu."
    engine_line={"ready":"Model tekstowy działa lokalnie.","offline":"Model tekstowy nie jest uruchomiony.","configured":"Model tekstowy jest skonfigurowany; nie sprawdzałem teraz jego gotowości."}.get(engine,"Model tekstowy nie jest uruchomiony.")
    start=" Uruchom aplikację ponownie z modelem tekstowym." if platform=="windows" else " Kliknij Włącz rozmowę."
    if topic=="engine":
        if preview and managed and engine=="offline":
            return engine_line+" Wybrany model rozmowy uruchomię automatycznie przy pytaniu wymagającym AI, jeśli wystarczy RAM-u."
        return engine_line+(" Wybrany model to profil wyłącznie do prób rozmowy." if preview else start if engine=="offline" else "")
    if topic=="github":return online+(" Automatyczne zadania warsztatu są włączone w wybranym zakresie." if repo and auto else "")
    if topic=="material":return "Tak. Mogę lokalnie tworzyć tekstury PBR, np. cegłę, beton i drewno, z czterema mapami. Nie potrzebuję do tego modelu tekstowego ani GitHuba."
    if topic=="photo":return "Mogę przygotować zadanie generatora zdjęć w warsztacie GitHub i pokazać zweryfikowany wynik w czacie. "+online
    if topic=="model":
        if preview:return "Mogę lokalnie tworzyć proste własne modele GLB z części, także stół z opisu wymiarów i kolorów, oraz pokazać uproszczony podgląd bez GitHuba. Złożone dowolne modele nie są jeszcze obsługiwane. Realistyczny render wymaga dodatkowego narzędzia. "+online
        return "Mogę lokalnie tworzyć proste własne modele GLB z części i wybranych opisów, a także przygotować zadanie dla Blendera. Złożone dowolne modele nie są jeszcze obsługiwane. "+(engine_line+" " if engine=="offline" else "")+online
    if topic=="code":
        if preview and managed:return "Tak. Opisz problem w wybranym folderze. Jeśli zapisany model kodowania Qwen3 4B lub Qwen Coder 7B mieści się w RAM-ie, użyję go tylko na czas programowania. Zmiany do przeglądu."
        if preview:return "Ten profil rozmowy służy do prób rozmowy. Do proponowania kodu wybierz inny profil."
        if engine=="offline":return "Mogę odczytywać pliki wybranego projektu i przygotować kilka rozpoznanych prostych poprawek bez modelu, np. wybrany błąd licznika. Do innych analiz aplikacja potrzebuje modelu tekstowego."+start
        return "Mogę analizować wybrany projekt i przygotować poprawki do zatwierdzenia. "+engine_line
    if preview:
        return "Rozmawiam, odczytuję strony i wybrane pliki, tworzę tekstury PBR oraz przygotowuję zdjęcia i proste modele 3D. Do automatycznych poprawek kodu potrzebuję profilu programistycznego. "+("Mogę go przełączyć tymczasowo, jeśli jest zapisany i mieści się w RAM-ie. " if managed else "")+online
    return "Mogę rozmawiać po polsku, analizować kod, proponować zmiany, czytać publiczne strony, tworzyć tekstury PBR i zlecać zdjęcia lub proste modele 3D. "+engine_line+(" "+start.strip() if engine=="offline" else "")+" "+online
