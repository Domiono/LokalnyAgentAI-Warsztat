"""Explicit fresh, read-only status check of configured GitHub scope."""
from natural_chat import fold
from workshop import public_status
def request(text):
    return fold(text).rstrip(" .!?") in ("sprawdz polaczenie z githubem","sprawdz czy github dziala","czy github dziala","sprawdz dostep do githuba","sprawdz warsztat github")
def report(repo):
    if repo is None:
        return ("Publiczny odczyt warsztatu potwierdzony." if public_status() else "Nie potwierdziłem publicznego odczytu warsztatu.")+" Brak połączonej sesji GitHub do działania. Nie sprawdzałem zapisu ani nie uruchamiałem zadań."
    try:info=repo.check_readiness()
    except Exception:return "Nie potwierdziłem aktualnego odczytu wybranego repozytorium. Nie zmieniałem ustawień, nie uruchamiałem zadań."
    out="Odczyt wybranego repozytorium potwierdzony: "+info["repo"]+"."
    out+=(" Liczba aktywnych workflow w pierwszych 30 wynikach: "+str(info["workflows"])+"." if info["workflows"] is not None else " Nie potwierdziłem odczytu workflow.")
    return out+" Nie sprawdzałem uprawnień zapisu, nie utworzyłem gałęzi i nie uruchamiałem zadań."
