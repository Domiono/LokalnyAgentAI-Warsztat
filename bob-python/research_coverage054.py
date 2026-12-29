"""Honest bounded research coverage; no unverified content used as evidence."""
def summary(candidates, attempts, accepted, limited, failed, irrelevant, duplicate):
    if not any((limited,failed,irrelevant,duplicate,candidates-attempts)):return ""
    return (f"Zakres sprawdzenia: {attempts}/{candidates} możliwych odczytów, {accepted} pasujących stron. "
            f"Nieudane: limit {limited}, błąd odczytu {failed}, brak pasującej treści {irrelevant}, powtórzona strona {duplicate}. "
            f"Bez próby odczytu: {max(0,candidates-attempts)}. Niesprawdzone wyniki nie są źródłami.\n")
